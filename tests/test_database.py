import pandas as pd
import pytest

from app.tools import database


def test_load_table(monkeypatch, tmp_path):
    """Check whether a CSV table loads correctly."""
    file_path = tmp_path / "doctors.csv"
    pd.DataFrame({
        "doctor_id": ["D001"],
        "name": ["Dr. Ravi"]
    }).to_csv(file_path, index=False)

    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    result = database.load_table("doctors")

    assert len(result) == 1
    assert result.iloc[0]["name"] == "Dr. Ravi"


def test_get_record(monkeypatch, tmp_path):
    """Check whether records can be searched."""
    file_path = tmp_path / "doctors.csv"
    pd.DataFrame({
        "doctor_id": ["D001", "D002"],
        "name": ["Dr. Ravi", "Dr. Priya"]
    }).to_csv(file_path, index=False)

    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    result = database.get_record("doctors", "name", "ravi")

    assert len(result) == 1
    assert result[0]["name"] == "Dr. Ravi"


def test_invalid_table():
    """Reject unknown table names."""
    with pytest.raises(ValueError):
        database.load_table("unknown")


def test_invalid_column(monkeypatch, tmp_path):
    """Reject unknown column names."""
    file_path = tmp_path / "doctors.csv"
    pd.DataFrame({"name": ["Dr. Ravi"]}).to_csv(file_path, index=False)

    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    with pytest.raises(ValueError):
        database.get_record("doctors", "age", "30")