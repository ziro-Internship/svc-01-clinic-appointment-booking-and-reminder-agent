
"""Mock document tools for clinic appointment records."""

import json
from datetime import datetime

from langchain_core.tools import tool

MOCK_DOCUMENTS = {}


@tool
def generate_appointment_document(
    appointment_id: str,
    patient_name: str,
    doctor_name: str,
    appointment_date: str,
    appointment_time: str,
) -> str:
    """Generate a mock appointment confirmation document."""

    if not appointment_id.strip():
        raise ValueError("Appointment ID is required.")

    if not patient_name.strip():
        raise ValueError("Patient name is required.")

    if not doctor_name.strip():
        raise ValueError("Doctor name is required.")

    try:
        datetime.strptime(
            f"{appointment_date} {appointment_time}",
            "%Y-%m-%d %H:%M",
        )
    except ValueError:
        raise ValueError("Use date YYYY-MM-DD and time HH:MM.")

    if appointment_id in MOCK_DOCUMENTS:
        raise ValueError("Document already exists for this appointment.")

    document = {
        "document_id": f"DOC-{appointment_id}",
        "appointment_id": appointment_id,
        "patient_name": patient_name,
        "doctor_name": doctor_name,
        "appointment_date": appointment_date,
        "appointment_time": appointment_time,
        "document_type": "appointment_confirmation",
        "demo_only": True,
    }

    MOCK_DOCUMENTS[appointment_id] = document

    return json.dumps(document)


@tool
def get_appointment_document(appointment_id: str) -> str:
    """Retrieve a generated mock appointment document."""

    if not appointment_id.strip():
        raise ValueError("Appointment ID is required.")

    document = MOCK_DOCUMENTS.get(appointment_id)

    if not document:
        return json.dumps({
            "status": "not_found",
            "appointment_id": appointment_id,
        })

    return json.dumps(document)
