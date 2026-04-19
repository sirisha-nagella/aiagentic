"""
FastAPI route definitions for the Diabetes Care Chatbot API.

Endpoints:
    GET  /api/health                   — liveness + RAG status check
    POST /api/chat                     — create a new chat session (returns session_id)
    POST /api/chat/message             — single-turn non-streaming chat
    WS   /ws/chat/{session_id}         — WebSocket streaming chat
"""
import json
import logging
import os
import uuid

from anthropic import AsyncAnthropic
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse

from backend.agents.orchestrator import OrchestratorAgent
from backend.api.models import ChatRequest, ChatResponse, HealthResponse, VitalSigns
from backend.rag.retriever import DiabetesRetriever

logger = logging.getLogger(__name__)

router = APIRouter()

# ---------------------------------------------------------------------------
# Shared retriever (initialised once at import time)
# ---------------------------------------------------------------------------
retriever = DiabetesRetriever()


# ---------------------------------------------------------------------------
# Helper — build a per-request Anthropic client + orchestrator
# ---------------------------------------------------------------------------


def _build_orchestrator() -> OrchestratorAgent:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="ANTHROPIC_API_KEY environment variable is not set.",
        )
    client = AsyncAnthropic(api_key=api_key)
    return OrchestratorAgent(client=client, retriever=retriever)


def _vitals_to_dict(vitals: VitalSigns | None) -> dict | None:
    if vitals is None:
        return None
    return vitals.model_dump(exclude_none=False)


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------


@router.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health_check() -> HealthResponse:
    """
    Returns the API health status and information about the RAG vector store.
    """
    try:
        count = retriever.store.count()
    except Exception as exc:  # noqa: BLE001
        logger.error("Failed to query vector store count: %s", exc)
        count = 0

    return HealthResponse(
        status="ok",
        rag_populated=count > 0,
        documents_count=count,
    )


# ---------------------------------------------------------------------------
# Session creation
# ---------------------------------------------------------------------------


@router.post("/api/chat", tags=["Chat"])
async def create_session() -> JSONResponse:
    """
    Create a new chat session and return a session UUID.
    The session ID should be passed to subsequent WebSocket or message requests.
    """
    session_id = str(uuid.uuid4())
    logger.info("Created new session: %s", session_id)
    return JSONResponse(content={"session_id": session_id})


# ---------------------------------------------------------------------------
# Non-streaming HTTP chat endpoint
# ---------------------------------------------------------------------------


@router.post("/api/chat/message", response_model=ChatResponse, tags=["Chat"])
async def send_message(request: ChatRequest) -> ChatResponse:
    """
    Single-turn non-streaming chat endpoint.

    Collects the full streaming response internally and returns it as a single
    ``ChatResponse``. Useful for clients that do not support WebSockets.
    """
    session_id = request.session_id or str(uuid.uuid4())
    orchestrator = _build_orchestrator()
    vitals_dict = _vitals_to_dict(request.vitals)

    full_response_parts: list[str] = []
    try:
        async for chunk in orchestrator.stream_response(request.message, vitals_dict):
            if chunk.get("type") == "token":
                full_response_parts.append(chunk["content"])
            elif chunk.get("type") == "error":
                raise HTTPException(status_code=500, detail=chunk["content"])
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.exception("Error during chat message handling: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return ChatResponse(
        session_id=session_id,
        message="".join(full_response_parts),
    )


# ---------------------------------------------------------------------------
# WebSocket streaming chat endpoint
# ---------------------------------------------------------------------------


@router.websocket("/ws/chat/{session_id}")
async def websocket_chat(websocket: WebSocket, session_id: str) -> None:
    """
    WebSocket endpoint for real-time streaming chat.

    Client sends JSON:
        {"message": "...", "vitals": {...} | null}

    Server streams JSON frames:
        {"type": "token",      "content": "..."}
        {"type": "tool_start", "name":    "..."}
        {"type": "tool_end",   "name":    "..."}
        {"type": "done",       "citations": [...]}
        {"type": "error",      "content": "..."}

    The WebSocket remains open until the client disconnects, allowing multiple
    conversation turns within a single session.
    """
    await websocket.accept()
    logger.info("WebSocket connection accepted for session %s", session_id)

    try:
        orchestrator = _build_orchestrator()
    except HTTPException as exc:
        await websocket.send_text(
            json.dumps({"type": "error", "content": exc.detail})
        )
        await websocket.close()
        return

    try:
        while True:
            raw_data = await websocket.receive_text()

            try:
                payload = json.loads(raw_data)
            except json.JSONDecodeError:
                await websocket.send_text(
                    json.dumps({"type": "error", "content": "Invalid JSON payload."})
                )
                continue

            message: str = payload.get("message", "").strip()
            if not message:
                await websocket.send_text(
                    json.dumps({"type": "error", "content": "Empty message — nothing to process."})
                )
                continue

            raw_vitals = payload.get("vitals", None)
            vitals_dict: dict | None = None
            if raw_vitals and isinstance(raw_vitals, dict):
                try:
                    # Validate via Pydantic then convert back to plain dict
                    vitals_obj = VitalSigns(**raw_vitals)
                    vitals_dict = vitals_obj.model_dump(exclude_none=False)
                except Exception as exc:  # noqa: BLE001
                    await websocket.send_text(
                        json.dumps({"type": "error", "content": f"Invalid vitals: {exc}"})
                    )
                    continue

            logger.info("Session %s processing message: %r", session_id, message[:80])

            async for chunk in orchestrator.stream_response(message, vitals_dict):
                await websocket.send_text(json.dumps(chunk))

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected for session %s", session_id)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected error in WebSocket session %s: %s", session_id, exc)
        try:
            await websocket.send_text(
                json.dumps({"type": "error", "content": f"Server error: {exc}"})
            )
        except Exception:  # noqa: BLE001
            pass
    finally:
        logger.info("WebSocket session %s closed.", session_id)
