"""
Pydantic v2 request/response models for the Diabetes Care Chatbot API.
"""
from typing import Optional

from pydantic import BaseModel, Field


class VitalSigns(BaseModel):
    """
    Patient vital signs — all fields are optional so the client can send
    only the values that are available.
    """

    blood_glucose_mgdl: Optional[float] = Field(
        default=None,
        description="Blood glucose measurement in mg/dL.",
        gt=0,
    )
    blood_glucose_type: Optional[str] = Field(
        default="fasting",
        description="Type of blood glucose measurement: 'fasting' or 'post_meal'.",
        pattern="^(fasting|post_meal)$",
    )
    hba1c_percent: Optional[float] = Field(
        default=None,
        description="HbA1c as a percentage (e.g. 6.5).",
        gt=0,
        lt=30,
    )
    systolic_bp: Optional[int] = Field(
        default=None,
        description="Systolic blood pressure in mmHg.",
        gt=0,
    )
    diastolic_bp: Optional[int] = Field(
        default=None,
        description="Diastolic blood pressure in mmHg.",
        gt=0,
    )
    weight_kg: Optional[float] = Field(
        default=None,
        description="Body weight in kilograms.",
        gt=0,
    )
    height_cm: Optional[float] = Field(
        default=None,
        description="Height in centimetres.",
        gt=0,
    )
    medications: Optional[list[str]] = Field(
        default_factory=list,
        description="List of current medication names.",
    )

    model_config = {"json_schema_extra": {"examples": [
        {
            "blood_glucose_mgdl": 145.0,
            "blood_glucose_type": "fasting",
            "hba1c_percent": 7.2,
            "systolic_bp": 128,
            "diastolic_bp": 82,
            "weight_kg": 85.0,
            "height_cm": 172.0,
            "medications": ["Metformin 500 mg", "Insulin glargine"],
        }
    ]}}


class ChatRequest(BaseModel):
    """Incoming chat message from the client."""

    message: str = Field(
        ...,
        description="The patient's message or question.",
        min_length=1,
        max_length=4000,
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Existing session identifier (UUID). Omit to create a new session.",
    )
    vitals: Optional[VitalSigns] = Field(
        default=None,
        description="Optional patient vitals to include in the context.",
    )

    model_config = {"json_schema_extra": {"examples": [
        {
            "message": "My fasting blood sugar is 145 mg/dL. Is that concerning?",
            "session_id": None,
            "vitals": {
                "blood_glucose_mgdl": 145.0,
                "blood_glucose_type": "fasting",
            },
        }
    ]}}


class ChatResponse(BaseModel):
    """Response returned from the non-streaming /api/chat/message endpoint."""

    session_id: str = Field(..., description="Session UUID for this conversation.")
    message: str = Field(..., description="The assistant's response text.")


class HealthResponse(BaseModel):
    """Response from the /api/health endpoint."""

    status: str = Field(default="ok", description="API health status.")
    rag_populated: bool = Field(
        ..., description="Whether the ChromaDB vector store has been populated."
    )
    documents_count: int = Field(
        ..., description="Number of document chunks currently in the vector store."
    )
