import json
import pytest

from app.tools.messaging import send_appointment_message


def test_send_confirmation_message():
    result = send_appointment_message.invoke({
        "patient_name": "Rahul",
        "phone": "9876543210",
        "appointment_date": "2026-12-22",
        "appointment_time": "10:30 AM",
        "message_type": "confirmation",
    })

    data = json.loads(result)

    assert data["status"] == "demo_only"
    assert data["channel"] == "mock_whatsapp"
    assert data["message_type"] == "confirmation"
    assert data["sent"] is False
    assert "confirmed" in data["message"]


def test_send_reminder_message():
    result = send_appointment_message.invoke({
        "patient_name": "Rahul",
        "phone": "9876543210",
        "appointment_date": "2026-12-22",
        "appointment_time": "10:30 AM",
        "message_type": "reminder",
    })

    data = json.loads(result)

    assert data["message_type"] == "reminder"
    assert data["sent"] is False
    assert "reminder" in data["message"]


def test_empty_patient_name():
    with pytest.raises(ValueError):
        send_appointment_message.invoke({
            "patient_name": "",
            "phone": "9876543210",
            "appointment_date": "2026-12-22",
            "appointment_time": "10:30 AM",
            "message_type": "confirmation",
        })


def test_empty_phone_number():
    with pytest.raises(ValueError):
        send_appointment_message.invoke({
            "patient_name": "Rahul",
            "phone": "",
            "appointment_date": "2026-12-22",
            "appointment_time": "10:30 AM",
            "message_type": "confirmation",
        })


def test_invalid_message_type():
    with pytest.raises(ValueError):
        send_appointment_message.invoke({
            "patient_name": "Rahul",
            "phone": "9876543210",
            "appointment_date": "2026-12-22",
            "appointment_time": "10:30 AM",
            "message_type": "invalid",
        })