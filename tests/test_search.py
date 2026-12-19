import pandas as pd

from app.tools import search


def test_search_doctors(monkeypatch):
    """Check doctor search."""
    monkeypatch.setattr(
        search,
        "load_table",
        lambda name: pd.DataFrame({
            "name": ["Dr. Ravi", "Dr. Priya"],
            "specialization": ["Cardiology", "Dermatology"],
        }),
    )

    result = search.search_doctors.invoke({"query": "cardiology"})

    assert "Dr. Ravi" in result
    assert "Dr. Priya" not in result


def test_search_services(monkeypatch):
    """Check service search."""
    monkeypatch.setattr(
        search,
        "load_table",
        lambda name: pd.DataFrame({
            "service_name": [
                "General Consultation",
                "Cardiology Consultation",
            ],
        }),
    )

    result = search.search_services.invoke({"query": "cardiology"})

    assert "Cardiology Consultation" in result
    assert "General Consultation" not in result


def test_search_doctors_empty_query():
    """Check empty doctor search."""
    result = search.search_doctors.invoke({"query": "   "})

    assert result == "No search query provided."


def test_search_services_empty_query():
    """Check empty service search."""
    result = search.search_services.invoke({"query": ""})

    assert result == "No search query provided."