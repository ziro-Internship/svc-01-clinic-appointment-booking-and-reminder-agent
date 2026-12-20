
import json
import pytest

from app.tools.payments import (
    MOCK_PAYMENTS,
    record_mock_payment,
    check_payment_status,
)


@pytest.fixture(autouse=True)
def clear_mock_payments():
    MOCK_PAYMENTS.clear()


def test_record_mock_payment():
    result = record_mock_payment.invoke({
        "appointment_id": "APT001",
        "amount": 500,
        "payment_method": "upi",
    })

    data = json.loads(result)

    assert data["appointment_id"] == "APT001"
    assert data["amount"] == 500
    assert data["payment_method"] == "upi"
    assert data["status"] == "demo_recorded"
    assert data["real_payment"] is False


def test_check_payment_status():
    record_mock_payment.invoke({
        "appointment_id": "APT002",
        "amount": 300,
        "payment_method": "cash",
    })

    result = check_payment_status.invoke({
        "appointment_id": "APT002"
    })

    data = json.loads(result)

    assert data["status"] == "demo_recorded"
    assert data["appointment_id"] == "APT002"


def test_payment_not_found():
    result = check_payment_status.invoke({
        "appointment_id": "APT999"
    })

    data = json.loads(result)

    assert data["status"] == "not_found"


def test_invalid_amount():
    with pytest.raises(ValueError):
        record_mock_payment.invoke({
            "appointment_id": "APT003",
            "amount": 0,
            "payment_method": "cash",
        })


def test_invalid_payment_method():
    with pytest.raises(ValueError):
        record_mock_payment.invoke({
            "appointment_id": "APT004",
            "amount": 500,
            "payment_method": "bitcoin",
        })


def test_empty_appointment_id():
    with pytest.raises(ValueError):
        record_mock_payment.invoke({
            "appointment_id": "",
            "amount": 500,
            "payment_method": "upi",
        })
