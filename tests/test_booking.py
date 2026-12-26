
import pandas as pd
import pytest

from app.tools import booking, database


@pytest.fixture
def clinic_data(tmp_path, monkeypatch):
    """Create temporary clinic CSV files for booking tests."""

    pd.DataFrame([
        {
            "patient_id": 1,
            "patient_name": "Aryan Maharaj",
            "phone_number": "+910000000001",
            "created_at": "2026-10-22 10:00:00",
        }
    ]).to_csv(tmp_path / "patients.csv", index=False)

    pd.DataFrame([
        {
            "doctor_id": 101,
            "doctor_name": "Dr. Niharika Sunder",
            "specialization": "General Physician",
            "is_active": True,
        }
    ]).to_csv(tmp_path / "doctors.csv", index=False)

    pd.DataFrame([
        {
            "service_id": 201,
            "service_name": "General Consultation",
            "duration_minutes": 30,
            "consultation_fee_inr": 500,
            "is_active": True,
        }
    ]).to_csv(tmp_path / "services.csv", index=False)

    pd.DataFrame([
        {
            "slot_id": 301,
            "doctor_id": 101,
            "slot_date": "2026-12-27",
            "start_time": "10:00",
            "end_time": "10:30",
            "status": "AVAILABLE",
        }
    ]).to_csv(tmp_path / "availability.csv", index=False)

    pd.DataFrame(columns=[
        "appointment_id", "patient_id", "doctor_id",
        "service_id", "slot_id", "appointment_date",
        "appointment_time", "status", "created_at",
    ]).to_csv(tmp_path / "appointments.csv", index=False)

    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    return tmp_path


def test_successful_booking(clinic_data):
    result = booking.book_appointment.invoke({
        "patient_id": "1",
        "doctor_id": "101",
        "service_id": "201",
        "appointment_date": "2026-12-27",
        "appointment_time": "10:00",
    })

    appointments = pd.read_csv(clinic_data / "appointments.csv")
    availability = pd.read_csv(clinic_data / "availability.csv")

    assert len(appointments) == 1
    assert appointments.iloc[0]["appointment_id"] == 1
    assert appointments.iloc[0]["status"] == "BOOKED"
    assert availability.iloc[0]["status"] == "BOOKED"


def test_invalid_patient(clinic_data):
    with pytest.raises(ValueError, match="Patient not found"):
        booking.book_appointment.invoke({
            "patient_id": "999",
            "doctor_id": "101",
            "service_id": "201",
            "appointment_date": "2026-12-27",
            "appointment_time": "10:00",
        })


def test_unavailable_slot(clinic_data):
    availability_path = clinic_data / "availability.csv"
    availability = pd.read_csv(availability_path)
    availability.loc[0, "status"] = "BOOKED"
    availability.to_csv(availability_path, index=False)

    with pytest.raises(ValueError, match="not available"):
        booking.book_appointment.invoke({
            "patient_id": "1",
            "doctor_id": "101",
            "service_id": "201",
            "appointment_date": "2026-12-27",
            "appointment_time": "10:00",
        })


def test_duplicate_booking_is_rejected(clinic_data):
    booking.book_appointment.invoke({
        "patient_id": "1",
        "doctor_id": "101",
        "service_id": "201",
        "appointment_date": "2026-12-27",
        "appointment_time": "10:00",
    })

    with pytest.raises(ValueError, match="not available"):
        booking.book_appointment.invoke({
            "patient_id": "1",
            "doctor_id": "101",
            "service_id": "201",
            "appointment_date": "2026-12-27",
            "appointment_time": "10:00",
        })


def test_invalid_doctor(clinic_data):
    with pytest.raises(ValueError, match="Active doctor not found"):
        booking.book_appointment.invoke({
            "patient_id": "1",
            "doctor_id": "999",
            "service_id": "201",
            "appointment_date": "2026-12-27",
            "appointment_time": "10:00",
        })


def test_empty_patient_id(clinic_data):
    with pytest.raises(ValueError):
        booking.book_appointment.invoke({
            "patient_id": "",
            "doctor_id": "101",
            "service_id": "201",
            "appointment_date": "2026-12-27",
            "appointment_time": "10:00",
        })


def test_empty_doctor_id(clinic_data):
    with pytest.raises(ValueError):
        booking.book_appointment.invoke({
            "patient_id": "1",
            "doctor_id": "",
            "service_id": "201",
            "appointment_date": "2026-12-27",
            "appointment_time": "10:00",
        })


def test_invalid_service(clinic_data):
    with pytest.raises(ValueError, match="Active service not found"):
        booking.book_appointment.invoke({
            "patient_id": "1",
            "doctor_id": "101",
            "service_id": "999",
            "appointment_date": "2026-12-27",
            "appointment_time": "10:00",
        })


def test_invalid_appointment_date(clinic_data):
    with pytest.raises(ValueError, match="Use date"):
        booking.book_appointment.invoke({
            "patient_id": "1",
            "doctor_id": "101",
            "service_id": "201",
            "appointment_date": "27-12-2026",
            "appointment_time": "10:00",
        })

def test_invalid_appointment_time(clinic_data):
    with pytest.raises(ValueError, match="Use date"):
        booking.book_appointment.invoke({
            "patient_id": "1",
            "doctor_id": "101",
            "service_id": "201",
            "appointment_date": "2026-12-27",
            "appointment_time": "25:90",
        })


def test_booking_rolls_back_when_availability_save_fails(
    clinic_data, monkeypatch
):
    appointments_path = clinic_data / "appointments.csv"
    availability_path = clinic_data / "availability.csv"

    original_appointments = appointments_path.read_bytes()
    original_availability = availability_path.read_bytes()

    original_to_csv = pd.DataFrame.to_csv

    def failing_to_csv(self, path_or_buf=None, *args, **kwargs):
        if str(path_or_buf) == str(availability_path):
            raise OSError("Simulated availability write failure")

        return original_to_csv(self, path_or_buf, *args, **kwargs)

    monkeypatch.setattr(pd.DataFrame, "to_csv", failing_to_csv)

    with pytest.raises(OSError, match="Simulated"):
        booking.book_appointment.invoke({
            "patient_id": "1",
            "doctor_id": "101",
            "service_id": "201",
            "appointment_date": "2026-12-27",
            "appointment_time": "10:00",
        })

    assert appointments_path.read_bytes() == original_appointments
    assert availability_path.read_bytes() == original_availability
