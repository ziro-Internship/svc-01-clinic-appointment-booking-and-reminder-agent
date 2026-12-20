
"""Mock calendar tools for clinic appointments."""

import json
from datetime import datetime

from langchain_core.tools import tool

MOCK_EVENTS = {}


@tool
def check_calendar_availability(date: str, time: str) -> str:
    """Check whether a clinic appointment time is available."""

    try:
        datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
    except ValueError:
        raise ValueError("Use date YYYY-MM-DD and time HH:MM.")

    booked = any(
        event["date"] == date
        and event["time"] == time
        and event["status"] == "scheduled"
        for event in MOCK_EVENTS.values()
    )

    return json.dumps({
        "date": date,
        "time": time,
        "available": not booked,
        "demo_only": True,
    })


@tool
def create_calendar_event(
    appointment_id: str,
    patient_name: str,
    date: str,
    time: str,
) -> str:
    """Create a mock clinic calendar appointment."""

    if not appointment_id.strip():
        raise ValueError("Appointment ID is required.")

    if not patient_name.strip():
        raise ValueError("Patient name is required.")

    availability = json.loads(
        check_calendar_availability.invoke({
            "date": date,
            "time": time,
        })
    )

    if not availability["available"]:
        raise ValueError("This calendar slot is already booked.")

    if appointment_id in MOCK_EVENTS:
        raise ValueError("Appointment ID already exists.")

    event = {
        "appointment_id": appointment_id,
        "patient_name": patient_name,
        "date": date,
        "time": time,
        "status": "scheduled",
        "demo_only": True,
    }

    MOCK_EVENTS[appointment_id] = event

    return json.dumps(event)


@tool
def update_calendar_event(
    appointment_id: str,
    date: str,
    time: str,
) -> str:
    """Update a mock calendar appointment."""

    event = MOCK_EVENTS.get(appointment_id)

    if not event or event["status"] != "scheduled":
        raise ValueError("Scheduled appointment not found.")

    availability = json.loads(
        check_calendar_availability.invoke({
            "date": date,
            "time": time,
        })
    )

    if not availability["available"] and not (
        event["date"] == date and event["time"] == time
    ):
        raise ValueError("This calendar slot is already booked.")

    event["date"] = date
    event["time"] = time

    return json.dumps(event)


@tool
def cancel_calendar_event(appointment_id: str) -> str:
    """Cancel a mock calendar appointment."""

    event = MOCK_EVENTS.get(appointment_id)

    if not event or event["status"] != "scheduled":
        raise ValueError("Scheduled appointment not found.")

    event["status"] = "cancelled"

    return json.dumps(event)
