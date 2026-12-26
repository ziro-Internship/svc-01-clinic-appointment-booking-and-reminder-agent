
"""Persistent appointment booking using clinic CSV data."""

import json
from datetime import datetime

import pandas as pd
from langchain_core.tools import tool

from app.tools import database


@tool
def book_appointment(
    patient_id: str,
    doctor_id: str,
    service_id: str,
    appointment_date: str,
    appointment_time: str,
) -> str:
    """Book an appointment and save it to the clinic CSV files."""

    # Validate required IDs.
    patient_id = str(patient_id).strip()
    doctor_id = str(doctor_id).strip()
    service_id = str(service_id).strip()

    if not patient_id.isdigit() or int(patient_id) <= 0:
        raise ValueError("Invalid patient ID.")

    if not doctor_id.isdigit() or int(doctor_id) <= 0:
        raise ValueError("Invalid doctor ID.")

    if not service_id.isdigit() or int(service_id) <= 0:
        raise ValueError("Invalid service ID.")

    # Validate appointment date and time.
    try:
        parsed_datetime = datetime.strptime(
            f"{appointment_date} {appointment_time}",
            "%Y-%m-%d %H:%M",
        )

        if (
            parsed_datetime.strftime("%Y-%m-%d") != appointment_date
            or parsed_datetime.strftime("%H:%M") != appointment_time
        ):
            raise ValueError

    except (ValueError, TypeError):
        raise ValueError("Use date YYYY-MM-DD and time HH:MM.")

    data_dir = database.DATA_DIR
    appointments_path = data_dir / "appointments.csv"
    availability_path = data_dir / "availability.csv"

    # Load clinic data.
    patients = database.load_table("patients")
    doctors = database.load_table("doctors")
    services = database.load_table("services")
    availability = database.load_table("availability")
    appointments = database.load_table("appointments")

    # Validate patient.
    patient = patients[
        patients["patient_id"].astype(str) == patient_id
    ]
    if patient.empty:
        raise ValueError("Patient not found.")

    # Validate active doctor.
    doctor = doctors[
        (doctors["doctor_id"].astype(str) == doctor_id)
        & (doctors["is_active"].astype(str).str.lower() == "true")
    ]
    if doctor.empty:
        raise ValueError("Active doctor not found.")

    # Validate active service.
    service = services[
        (services["service_id"].astype(str) == service_id)
        & (services["is_active"].astype(str).str.lower() == "true")
    ]
    if service.empty:
        raise ValueError("Active service not found.")

    # Find the exact available slot.
    matching_slots = availability[
        (availability["doctor_id"].astype(str) == doctor_id)
        & (availability["slot_date"].astype(str) == appointment_date)
        & (availability["start_time"].astype(str) == appointment_time)
        & (availability["status"].astype(str).str.upper() == "AVAILABLE")
    ]

    if matching_slots.empty:
        raise ValueError("This appointment slot is not available.")

    slot = matching_slots.iloc[0]
    slot_id = str(slot["slot_id"])

    # Prevent duplicate active bookings.
    active_appointments = appointments[
        appointments["status"].astype(str).str.upper().isin(
            ["BOOKED", "RESCHEDULED"]
        )
    ]

    if (
        active_appointments["slot_id"].astype(str) == slot_id
    ).any():
        raise ValueError("This slot already has an active appointment.")

    # Generate the next numeric appointment ID.
    numeric_ids = pd.to_numeric(
        appointments["appointment_id"], errors="coerce"
    ).dropna()

    next_id = int(numeric_ids.max()) + 1 if not numeric_ids.empty else 1

    new_appointment = {
        "appointment_id": next_id,
        "patient_id": int(patient_id),
        "doctor_id": int(doctor_id),
        "service_id": int(service_id),
        "slot_id": int(slot_id),
        "appointment_date": appointment_date,
        "appointment_time": appointment_time,
        "status": "BOOKED",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    # Prepare updated CSV data before writing.
    updated_appointments = pd.concat(
        [appointments, pd.DataFrame([new_appointment])],
        ignore_index=True,
    )

    updated_availability = availability.copy()
    updated_availability.loc[
        updated_availability["slot_id"].astype(str) == slot_id,
        "status",
    ] = "BOOKED"

    # Save original files for rollback if writing fails.
    original_appointments = appointments_path.read_bytes()
    original_availability = availability_path.read_bytes()

    try:
        updated_appointments.to_csv(
            appointments_path, index=False
        )
        updated_availability.to_csv(
            availability_path, index=False
        )
    except Exception:
        appointments_path.write_bytes(original_appointments)
        availability_path.write_bytes(original_availability)
        raise

    return json.dumps({
        "success": True,
        "appointment": new_appointment,
        "message": "Appointment saved successfully.",
    })
