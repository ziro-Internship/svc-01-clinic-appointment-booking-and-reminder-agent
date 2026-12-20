
"""Mock payment tools for clinic appointments.

No real payments are processed or collected.
"""

import json

from langchain_core.tools import tool

# Temporary in-memory storage for demo payments.
MOCK_PAYMENTS = {}


@tool
def record_mock_payment(
    appointment_id: str,
    amount: float,
    payment_method: str,
) -> str:
    """Record a simulated appointment payment."""

    if not appointment_id.strip():
        raise ValueError("Appointment ID is required.")

    if amount <= 0:
        raise ValueError("Payment amount must be greater than zero.")

    payment_method = payment_method.strip().lower()

    if payment_method not in {"cash", "card", "upi"}:
        raise ValueError("Payment method must be cash, card, or upi.")

    payment = {
        "appointment_id": appointment_id,
        "amount": amount,
        "payment_method": payment_method,
        "status": "demo_recorded",
        "real_payment": False,
    }

    MOCK_PAYMENTS[appointment_id] = payment

    return json.dumps(payment)


@tool
def check_payment_status(appointment_id: str) -> str:
    """Check the status of a simulated appointment payment."""

    if not appointment_id.strip():
        raise ValueError("Appointment ID is required.")

    payment = MOCK_PAYMENTS.get(appointment_id)

    if payment is None:
        return json.dumps({
            "appointment_id": appointment_id,
            "status": "not_found",
            "real_payment": False,
        })

    return json.dumps(payment)
