from app.schemas import AgentResponse

def test_valid_booking_response():
    response = AgentResponse(
        intent="book_appointment",
        patient_name="Ravi",
        doctor_name="Dr. Kumar",
        appointment_date="2026-12-22",
        appointment_time="10:30",
        status="pending",
        message="Booking request prepared."
    )

    assert response.intent == "book_appointment"
    assert response.patient_name == "Ravi"
    assert response.doctor_name == "Dr. Kumar"
    assert response.status == "pending"


def test_general_response():
    response = AgentResponse(
        intent="general",
        status="completed",
        message="Hello! How can I help?"
    )

    assert response.intent == "general"
    assert response.patient_name is None
