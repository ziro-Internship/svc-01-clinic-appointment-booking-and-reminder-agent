"""Mock messaging tools for clinic appointment confirmations and reminders.

No real WhatsApp or SMS messages are sent.
"""

import json

from langchain_core.tools import tool


@tool
def send_appointment_message(
    patient_name: str,
    phone: str,
    appointment_date: str,
    appointment_time: str,
    message_type: str,
) -> str:
    """Prepare a mock appointment confirmation or reminder message."""

    if not patient_name.strip():
        raise ValueError("Patient name is required.")

    if not phone.strip():
        raise ValueError("Phone number is required.")

    if not appointment_date.strip():
        raise ValueError("Appointment date is required.")

    if not appointment_time.strip():
        raise ValueError("Appointment time is required.")

    message_type = message_type.strip().lower()

    if message_type not in {"confirmation", "reminder"}:
        raise ValueError(
            "Message type must be confirmation or reminder."
        )

    if message_type == "confirmation":
        message = (
            f"Hello {patient_name}, your clinic appointment is "
            f"confirmed for {appointment_date} at {appointment_time}."
        )
    else:
        message = (
            f"Hello {patient_name}, this is a reminder for your "
            f"clinic appointment on {appointment_date} at "
            f"{appointment_time}."
        )

    result = {
        "status": "demo_only",
        "channel": "mock_whatsapp",
        "recipient": phone,
        "message_type": message_type,
        "message": message,
        "sent": False,
    }

    return json.dumps(result, ensure_ascii=False)