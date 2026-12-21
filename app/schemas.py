
"""Structured output schemas for the clinic appointment agent."""

from typing import Literal, Optional

from pydantic import BaseModel, Field


class AgentResponse(BaseModel):
    """Predictable response format for clinic receptionist requests."""

    intent: Literal[
        "check_availability",
        "book_appointment",
        "reschedule_appointment",
        "cancel_appointment",
        "send_reminder",
        "lookup_record",
        "payment_status",
        "general"
    ] = Field(description="The user's request category")

    patient_name: Optional[str] = Field(
        default=None,
        description="Patient name, if provided"
    )

    doctor_name: Optional[str] = Field(
        default=None,
        description="Doctor name, if provided"
    )

    appointment_date: Optional[str] = Field(
        default=None,
        description="Appointment date in YYYY-MM-DD format"
    )

    appointment_time: Optional[str] = Field(
        default=None,
        description="Appointment time in HH:MM format"
    )

    status: Literal[
        "pending",
        "completed",
        "awaiting_approval",
        "failed"
    ] = Field(description="Current request status")

    message: str = Field(
        description="A short response for the receptionist"
    )
