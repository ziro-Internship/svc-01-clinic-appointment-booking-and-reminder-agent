
import json
import pytest

from app.tools.documents import (
    MOCK_DOCUMENTS,
    generate_appointment_document,
    get_appointment_document,
)


@pytest.fixture(autouse=True)
def clear_documents():
    MOCK_DOCUMENTS.clear()


def test_generate_appointment_document():
    result = generate_appointment_document.invoke({
        "appointment_id": "APT101",
        "patient_name": "Rahul",
        "doctor_name": "Dr. Sharma",
        "appointment_date": "2026-12-22",
        "appointment_time": "10:30",
    })

    data = json.loads(result)

    assert data["document_id"] == "DOC-APT101"
    assert data["patient_name"] == "Rahul"
    assert data["doctor_name"] == "Dr. Sharma"
    assert data["demo_only"] is True


def test_get_appointment_document():
    generate_appointment_document.invoke({
        "appointment_id": "APT101",
        "patient_name": "Rahul",
        "doctor_name": "Dr. Sharma",
        "appointment_date": "2026-12-22",
        "appointment_time": "10:30",
    })

    result = get_appointment_document.invoke({
        "appointment_id": "APT101"
    })

    data = json.loads(result)

    assert data["appointment_id"] == "APT101"
    assert data["document_type"] == "appointment_confirmation"


def test_document_not_found():
    result = get_appointment_document.invoke({
        "appointment_id": "UNKNOWN"
    })

    data = json.loads(result)

    assert data["status"] == "not_found"


def test_empty_appointment_id():
    with pytest.raises(ValueError):
        get_appointment_document.invoke({
            "appointment_id": ""
        })


def test_empty_patient_name():
    with pytest.raises(ValueError):
        generate_appointment_document.invoke({
            "appointment_id": "APT101",
            "patient_name": "",
            "doctor_name": "Dr. Sharma",
            "appointment_date": "2026-12-22",
            "appointment_time": "10:30",
        })


def test_invalid_date_format():
    with pytest.raises(ValueError):
        generate_appointment_document.invoke({
            "appointment_id": "APT101",
            "patient_name": "Rahul",
            "doctor_name": "Dr. Sharma",
            "appointment_date": "22-12-2026",
            "appointment_time": "10:30",
        })


def test_duplicate_document_prevented():
    details = {
        "appointment_id": "APT101",
        "patient_name": "Rahul",
        "doctor_name": "Dr. Sharma",
        "appointment_date": "2026-12-22",
        "appointment_time": "10:30",
    }

    generate_appointment_document.invoke(details)

    with pytest.raises(ValueError):
        generate_appointment_document.invoke(details)
