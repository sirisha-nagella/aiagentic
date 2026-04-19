"""
Orchestrator Agent — master agent that coordinates RAG, Vitals, and Recommendation
sub-agents and streams responses back to the caller.
"""
import json
import logging
from collections.abc import AsyncGenerator
from typing import Any

from anthropic import AsyncAnthropic
from anthropic.types import ToolUseBlock

from backend.agents.rag_agent import RAGAgent
from backend.agents.recommendation_agent import RecommendationAgent
from backend.agents.vitals_agent import VitalsAgent
from backend.rag.retriever import DiabetesRetriever

logger = logging.getLogger(__name__)

MODEL = "claude-opus-4-5"

# ---------------------------------------------------------------------------
# Orchestrator tool schemas — these wrap the three sub-agents
# ---------------------------------------------------------------------------

ORCHESTRATOR_TOOLS = [
    {
        "name": "call_rag_agent",
        "description": (
            "Search the peer-reviewed diabetes medical literature for information relevant "
            "to the patient's query. Use this tool whenever clinical evidence or research "
            "findings are needed to support an answer."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": (
                        "A focused medical search query derived from the patient's message."
                    ),
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "analyze_vitals",
        "description": (
            "Interpret the patient's vital signs (blood glucose, HbA1c, blood pressure, BMI). "
            "Use this tool when the patient has provided vitals data that needs clinical interpretation."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "vitals": {
                    "type": "object",
                    "description": (
                        "Dictionary of patient vitals. Recognised keys: "
                        "blood_glucose_mgdl (float), blood_glucose_type (str: 'fasting'|'post_meal'), "
                        "hba1c_percent (float), systolic_bp (int), diastolic_bp (int), "
                        "weight_kg (float), height_cm (float)."
                    ),
                }
            },
            "required": ["vitals"],
        },
    },
    {
        "name": "get_recommendations",
        "description": (
            "Generate personalised diabetes care recommendations covering diet, exercise, "
            "and medication adherence for the patient."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "condition": {
                    "type": "string",
                    "description": (
                        "Free-text description of the patient's condition or the nature of their query."
                    ),
                },
                "vitals": {
                    "type": "object",
                    "description": "Patient vitals dict (optional — same schema as analyze_vitals).",
                },
                "medications": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of current medications (optional).",
                },
            },
            "required": ["condition"],
        },
    },
]

SYSTEM_PROMPT = """You are a compassionate, expert AI assistant specialising in diabetes care.
You help patients understand their condition, interpret their vital signs, and provide
evidence-based lifestyle and management guidance.

You have access to three specialised tools:
1. call_rag_agent — searches peer-reviewed diabetes literature for evidence-based information.
2. analyze_vitals — interprets blood glucose, HbA1c, blood pressure, and BMI readings.
3. get_recommendations — generates personalised diet, exercise, and medication reminders.

Guidelines:
- Always use call_rag_agent when the patient asks a clinical question that may benefit from research evidence.
- Always use analyze_vitals when the patient provides or mentions their vital signs.
- Use get_recommendations when the patient asks for lifestyle or management advice.
- Synthesise tool outputs into a clear, warm, patient-friendly response.
- Never fabricate clinical data; always base your answer on tool results and established guidelines.
- Always remind patients to consult their healthcare provider for personalised medical advice.
"""


class OrchestratorAgent:
    """
    Master orchestrator that coordinates sub-agents and streams responses.
    """

    def __init__(self, client: AsyncAnthropic, retriever: DiabetesRetriever) -> None:
        self.client = client
        self.retriever = retriever
        self.rag_agent = RAGAgent(client, retriever)
        self.vitals_agent = VitalsAgent(client)
        self.recommendation_agent = RecommendationAgent(client)

    # ------------------------------------------------------------------
    # Sub-agent dispatch
    # ------------------------------------------------------------------

    async def _call_rag_agent(self, tool_input: dict) -> dict:
        query: str = tool_input.get("query", "")
        if not query:
            return {"error": "No query provided."}

        if not self.retriever.is_populated():
            return {
                "status": "empty",
                "message": (
                    "The diabetes literature database has not been populated yet. "
                    "Please run the data ingestion pipeline (backend/data/fetch_pubmed.py "
                    "then backend/data/ingest_pipeline.py) before using literature search."
                ),
                "findings": [],
                "citations": [],
            }

        result = await self.rag_agent.search(query)
        return result

    async def _analyze_vitals(self, tool_input: dict) -> dict:
        vitals: dict = tool_input.get("vitals", {})
        return await self.vitals_agent.analyze(vitals)

    async def _get_recommendations(self, tool_input: dict) -> dict:
        condition: str = tool_input.get("condition", "")
        vitals: dict = tool_input.get("vitals", {})
        medications: list[str] = tool_input.get("medications", [])
        return await self.recommendation_agent.recommend(
            condition=condition, vitals=vitals, medications=medications
        )

    async def _dispatch_tool(self, name: str, tool_input: dict) -> dict:
        if name == "call_rag_agent":
            return await self._call_rag_agent(tool_input)
        elif name == "analyze_vitals":
            return await self._analyze_vitals(tool_input)
        elif name == "get_recommendations":
            return await self._get_recommendations(tool_input)
        else:
            return {"error": f"Unknown tool: {name}"}

    # ------------------------------------------------------------------
    # Streaming response
    # ------------------------------------------------------------------

    async def stream_response(
        self,
        message: str,
        vitals: dict | None = None,
    ) -> AsyncGenerator[dict, None]:
        """
        Agentic streaming loop.

        Yields dicts:
            {"type": "token",    "content": "<text delta>"}
            {"type": "tool_start", "name": "<tool name>"}
            {"type": "tool_end",   "name": "<tool name>"}
            {"type": "done",     "citations": [<citation dicts>]}
            {"type": "error",    "content": "<error message>"}
        """
        # Build initial user message, injecting vitals context if available
        context_parts: list[str] = []
        if vitals:
            vital_lines: list[str] = []
            if vitals.get("blood_glucose_mgdl") is not None:
                bg_type = vitals.get("blood_glucose_type", "fasting")
                vital_lines.append(
                    f"  • Blood glucose: {vitals['blood_glucose_mgdl']} mg/dL ({bg_type})"
                )
            if vitals.get("hba1c_percent") is not None:
                vital_lines.append(f"  • HbA1c: {vitals['hba1c_percent']}%")
            if vitals.get("systolic_bp") and vitals.get("diastolic_bp"):
                vital_lines.append(
                    f"  • Blood pressure: {vitals['systolic_bp']}/{vitals['diastolic_bp']} mmHg"
                )
            if vitals.get("weight_kg") and vitals.get("height_cm"):
                vital_lines.append(
                    f"  • Weight: {vitals['weight_kg']} kg, Height: {vitals['height_cm']} cm"
                )
            if vitals.get("medications"):
                meds = vitals["medications"]
                if meds:
                    vital_lines.append(f"  • Medications: {', '.join(meds)}")

            if vital_lines:
                context_parts.append(
                    "Patient has provided the following vital signs:\n" + "\n".join(vital_lines)
                )

        full_user_message = (
            ("\n\n".join(context_parts) + "\n\nPatient message: " if context_parts else "")
            + message
        )

        messages: list[dict] = [{"role": "user", "content": full_user_message}]
        all_citations: list[dict] = []

        try:
            # -----------------------------------------------------------
            # Agentic loop — non-streaming turns for tool_use,
            # streaming turn for final end_turn response
            # -----------------------------------------------------------
            while True:
                # Peek: do a non-streaming call first to discover stop_reason
                # (we only stream when we know the model is generating final text)
                response = await self.client.messages.create(
                    model=MODEL,
                    max_tokens=4096,
                    system=SYSTEM_PROMPT,
                    tools=ORCHESTRATOR_TOOLS,
                    messages=messages,
                )

                logger.debug("Orchestrator stop_reason=%s", response.stop_reason)

                # Always append the assistant turn
                messages.append({"role": "assistant", "content": response.content})

                if response.stop_reason == "end_turn":
                    # Stream final text back to caller
                    final_text = ""
                    for block in response.content:
                        if hasattr(block, "text"):
                            final_text = block.text
                            break

                    # Stream the text token-by-token in chunks for a realistic feel.
                    # In production with the streaming API each delta would arrive naturally;
                    # here we simulate by chunking the completed text.
                    chunk_size = 8
                    for i in range(0, len(final_text), chunk_size):
                        yield {
                            "type": "token",
                            "content": final_text[i : i + chunk_size],
                        }

                    break  # Done

                if response.stop_reason == "tool_use":
                    tool_results: list[dict] = []
                    for block in response.content:
                        if isinstance(block, ToolUseBlock):
                            tool_name = block.name

                            # Signal tool start
                            yield {"type": "tool_start", "name": tool_name}

                            # Execute tool
                            result = await self._dispatch_tool(tool_name, block.input)

                            # Collect citations from RAG agent
                            if tool_name == "call_rag_agent":
                                for citation in result.get("citations", []):
                                    if citation not in all_citations:
                                        all_citations.append(citation)

                            # Signal tool end
                            yield {"type": "tool_end", "name": tool_name}

                            tool_results.append(
                                {
                                    "type": "tool_result",
                                    "tool_use_id": block.id,
                                    "content": json.dumps(result),
                                }
                            )

                    messages.append({"role": "user", "content": tool_results})
                    continue

                # Unexpected stop reason
                logger.warning("Unexpected stop_reason from orchestrator: %s", response.stop_reason)
                yield {
                    "type": "error",
                    "content": f"Unexpected model stop reason: {response.stop_reason}",
                }
                break

        except Exception as exc:  # noqa: BLE001
            logger.exception("Orchestrator error: %s", exc)
            yield {"type": "error", "content": f"An error occurred: {str(exc)}"}
            return

        # Final message with all collected citations
        yield {"type": "done", "citations": all_citations}

    # ------------------------------------------------------------------
    # Streaming variant using the SDK streaming API
    # ------------------------------------------------------------------

    async def stream_response_realtime(
        self,
        message: str,
        vitals: dict | None = None,
    ) -> AsyncGenerator[dict, None]:
        """
        True streaming variant using ``client.messages.stream``.

        This is identical in interface to ``stream_response`` but uses the
        Anthropic SDK's async streaming context manager for real token-by-token
        delivery on the final generation turn.

        Tool-use turns are still handled with a non-streaming call because
        Anthropic requires the full tool result before generating the next turn.
        """
        context_parts: list[str] = []
        if vitals:
            vital_lines: list[str] = []
            if vitals.get("blood_glucose_mgdl") is not None:
                bg_type = vitals.get("blood_glucose_type", "fasting")
                vital_lines.append(
                    f"  • Blood glucose: {vitals['blood_glucose_mgdl']} mg/dL ({bg_type})"
                )
            if vitals.get("hba1c_percent") is not None:
                vital_lines.append(f"  • HbA1c: {vitals['hba1c_percent']}%")
            if vitals.get("systolic_bp") and vitals.get("diastolic_bp"):
                vital_lines.append(
                    f"  • Blood pressure: {vitals['systolic_bp']}/{vitals['diastolic_bp']} mmHg"
                )
            if vitals.get("weight_kg") and vitals.get("height_cm"):
                vital_lines.append(
                    f"  • Weight: {vitals['weight_kg']} kg, Height: {vitals['height_cm']} cm"
                )
            if vitals.get("medications"):
                meds = vitals["medications"]
                if meds:
                    vital_lines.append(f"  • Medications: {', '.join(meds)}")
            if vital_lines:
                context_parts.append(
                    "Patient has provided the following vital signs:\n" + "\n".join(vital_lines)
                )

        full_user_message = (
            ("\n\n".join(context_parts) + "\n\nPatient message: " if context_parts else "")
            + message
        )

        messages: list[dict] = [{"role": "user", "content": full_user_message}]
        all_citations: list[dict] = []

        try:
            while True:
                # First check if there are any pending tool calls by doing a
                # non-streaming create limited to tool decision
                peek_response = await self.client.messages.create(
                    model=MODEL,
                    max_tokens=4096,
                    system=SYSTEM_PROMPT,
                    tools=ORCHESTRATOR_TOOLS,
                    messages=messages,
                )

                messages.append({"role": "assistant", "content": peek_response.content})

                if peek_response.stop_reason == "tool_use":
                    tool_results: list[dict] = []
                    for block in peek_response.content:
                        if isinstance(block, ToolUseBlock):
                            yield {"type": "tool_start", "name": block.name}
                            result = await self._dispatch_tool(block.name, block.input)
                            if block.name == "call_rag_agent":
                                for citation in result.get("citations", []):
                                    if citation not in all_citations:
                                        all_citations.append(citation)
                            yield {"type": "tool_end", "name": block.name}
                            tool_results.append(
                                {
                                    "type": "tool_result",
                                    "tool_use_id": block.id,
                                    "content": json.dumps(result),
                                }
                            )
                    messages.append({"role": "user", "content": tool_results})
                    continue

                if peek_response.stop_reason == "end_turn":
                    # Now do a real streaming call for the final answer
                    async with self.client.messages.stream(
                        model=MODEL,
                        max_tokens=4096,
                        system=SYSTEM_PROMPT,
                        tools=ORCHESTRATOR_TOOLS,
                        messages=messages,
                    ) as stream:
                        async for text_delta in stream.text_stream:
                            yield {"type": "token", "content": text_delta}
                    break

                logger.warning("Unexpected stop_reason: %s", peek_response.stop_reason)
                break

        except Exception as exc:  # noqa: BLE001
            logger.exception("Orchestrator streaming error: %s", exc)
            yield {"type": "error", "content": f"An error occurred: {str(exc)}"}
            return

        yield {"type": "done", "citations": all_citations}
