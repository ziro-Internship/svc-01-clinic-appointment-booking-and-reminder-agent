
from app.tools.knowledge_base import retrieve_documents, search_clinic_policies


def test_retrieves_clinic_working_hours():
    results = retrieve_documents("clinic working hours")

    assert results
    assert any(
        "9:00 AM to 6:00 PM" in item["content"]
        for item in results
    )


def test_retrieves_appointment_policy():
    results = retrieve_documents("doctor available slots")

    assert results
    assert any(
        item["source"] == "appointment_policy.md"
        for item in results
    )


def test_retrieves_cancellation_policy():
    results = retrieve_documents("cancel or reschedule appointment")

    assert results
    assert any(
        item["source"] == "cancellation_policy.md"
        for item in results
    )


def test_empty_query_returns_no_results():
    assert retrieve_documents("") == []


def test_unknown_query_returns_no_results():
    assert retrieve_documents("volcano spaceship galaxy") == []


def test_policy_tool_returns_source_and_information():
    result = search_clinic_policies.invoke(
        {"query": "clinic working hours"}
    )

    assert "Source:" in result
    assert "Information:" in result
    assert "9:00 AM to 6:00 PM" in result
