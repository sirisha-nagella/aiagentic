"""
RAG Agent — searches the ChromaDB vector store for relevant diabetes literature
using Claude's tool-use capability.
"""
import json
import logging
from typing import Any

from anthropic import AsyncAnthropic
from anthropic.types import Message, ToolUseBlock

from backend.rag.retriever import DiabetesRetriever

logger = logging.getLogger(__name__)

MODEL = "claude-opus-4-5"

# ---------------------------------------------------------------------------
# Tool schema (Anthropic format)
# ---------------------------------------------------------------------------

SEARCH_TOOL = {
    "name": "search_diabetes_literature",
    "description": (
        "Search the diabetes medical literature vector store for relevant information. "
        "Returns the most semantically similar text chunks from published research papers "
        "along with their bibliographic metadata."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query — use clinical terminology for best results.",
            },
            "top_k": {
                "type": "integer",
                "description": "Maximum number of results to return (default 5).",
                "default": 5,
            },
        },
        "required": ["query"],
    },
}


class RAGAgent:
    """
    Uses Claude with tool-use to search the diabetes knowledge base and return
    structured findings with citations.
    """

    def __init__(self, client: AsyncAnthropic, retriever: DiabetesRetriever) -> None:
        self.client = client
        self.retriever = retriever

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _execute_search_tool(self, tool_input: dict) -> dict:
        """Call the retriever and format results for Claude's tool result."""
        query: str = tool_input.get("query", "")
        top_k: int = int(tool_input.get("top_k", 5))

        if not self.retriever.is_populated():
            return {
                "status": "empty",
                "message": (
                    "The diabetes literature database has not been populated yet. "
                    "Please run the data ingestion pipeline first."
                ),
                "results": [],
            }

        results = self.retriever.search(query, top_k=top_k)
        return {"status": "ok", "query": query, "results": results}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def search(self, query: str) -> dict:
        """
        Run an agentic loop to search the literature for *query*.

        Returns:
            {
                "findings": list[str],          # text passages
                "citations": list[{title, authors, year, pmid}]
            }
        """
        messages: list[dict] = [
            {
                "role": "user",
                "content": (
                    f"Search the diabetes medical literature for the following query and "
                    f"return the most relevant findings:\n\n{query}"
                ),
            }
        ]

        findings: list[str] = []
        citations: list[dict] = []

        # Agentic tool-use loop
        while True:
            response: Message = await self.client.messages.create(
                model=MODEL,
                max_tokens=2048,
                system=(
                    "You are a medical literature research assistant specialising in diabetes. "
                    "Use the search tool to find relevant information from peer-reviewed literature. "
                    "Always use the tool before answering — do not rely on prior knowledge alone."
                ),
                tools=[SEARCH_TOOL],
                messages=messages,
            )

            logger.debug("RAGAgent response stop_reason=%s", response.stop_reason)

            # Accumulate assistant message
            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                # Extract any final text the model may have produced
                for block in response.content:
                    if hasattr(block, "text"):
                        findings.append(block.text)
                break

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if isinstance(block, ToolUseBlock) and block.name == "search_diabetes_literature":
                        raw = self._execute_search_tool(block.input)
                        # Extract findings and citations from raw results
                        for result in raw.get("results", []):
                            findings.append(result.get("text", ""))
                            citations.append(
                                {
                                    "title": result.get("title", ""),
                                    "authors": result.get("authors", ""),
                                    "year": result.get("year", ""),
                                    "pmid": result.get("pmid", ""),
                                }
                            )
                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": json.dumps(raw),
                            }
                        )

                messages.append({"role": "user", "content": tool_results})
                continue

            # Unexpected stop reason — bail out
            logger.warning("Unexpected stop_reason: %s", response.stop_reason)
            break

        # Deduplicate citations by pmid
        seen_pmids: set[str] = set()
        unique_citations: list[dict] = []
        for c in citations:
            pmid = c.get("pmid", "")
            if pmid and pmid not in seen_pmids:
                seen_pmids.add(pmid)
                unique_citations.append(c)

        return {"findings": findings, "citations": unique_citations}
