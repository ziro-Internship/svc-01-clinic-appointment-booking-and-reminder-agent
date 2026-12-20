
import json
import pytest

from app.tools.calendar import (
    MOCK_EVENTS,
    check_calendar_availability,
    create_calendar_event,
    update_calendar_event,
    cancel_calendar_event,
)


@pytest.fixture(autouse=True)
def clear_calendar():
    MOCK_EVENTS.clear()


def test_check_available_slot():
    result = check_calendar_availability.invoke({
        "date": "2026-12-22",
        "time": "10:30",
    })

    data = json.loads(result)

    assert data["available"] is True
    assert data["demo_only"] is True


def test_create_calendar_event():
    result = create_calendar_event.invoke({
        "appointment_id": "APT101",
        "patient_name": "Rahul",
        "date": "2026-12-22",
        "time": "10:30",
    })

    data = json.loads(result)

    assert data["appointment_id"] == "APT101"
    assert data["patient_name"] == "Rahul"
    assert data["status"] == "scheduled"


def test_prevent_double_booking():
    create_calendar_event.invoke({
        "appointment_id": "APT101",
        "patient_name": "Rahul",
        "date": "2026-12-22",
        "time": "10:30",
    })

    with pytest.raises(ValueError):
        create_calendar_event.invoke({
            "appointment_id": "APT102",
            "patient_name": "Priya",
            "date": "2026-12-22",
            "time": "10:30",
        })


def test_update_calendar_event():
    create_calendar_event.invoke({
        "appointment_id": "APT101",
        "patient_name": "Rahul",
        "date": "2026-12-22",
        "time": "10:30",
    })

    result = update_calendar_event.invoke({
        "appointment_id": "APT101",
        "date": "2026-12-23",
        "time": "11:30",
    })

    data = json.loads(result)

    assert data["date"] == "2026-12-23"
    assert data["time"] == "11:30"


def test_cancel_calendar_event():
    create_calendar_event.invoke({
        "appointment_id": "APT101",
        "patient_name": "Rahul",
        "date": "2026-12-22",
        "time": "10:30",
    })

    result = cancel_calendar_event.invoke({
        "appointment_id": "APT101"
    })

    data = json.loads(result)

    assert data["status"] == "cancelled"


def test_invalid_date_format():
    with pytest.raises(ValueError):
        check_calendar_availability.invoke({
            "date": "22-12-2026",
            "time": "10:30",
        })


def test_cancel_unknown_appointment():
    with pytest.raises(ValueError):
        cancel_calendar_event.invoke({
            "appointment_id": "UNKNOWN"
        })
