from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def valid_learning_unit():
    return {
        "title": "Introduction to Fractions",
        "concept": "Fractions",
        "level": "K2",
        "outcome": "Students will understand basic fractions.",
        "estimated_minutes": 15,
        "source_ids": ["book_1"],
        "hard_prerequisite_ids": []
    }


def test_valid_input():
    unit = valid_learning_unit()

    response = client.post("/validate-learning-unit", json=unit)
    data = response.json()

    assert response.status_code == 200
    assert data["valid"] is True
    assert data["severity"] == "none"
    assert data["flags"] == []


def test_missing_source_ids_returns_warning():
    unit = valid_learning_unit()
    unit.pop("source_ids")

    response = client.post("/validate-learning-unit", json=unit)
    data = response.json()

    assert response.status_code == 200
    assert data["valid"] is True
    assert data["severity"] == "warning"
    assert "missing_source_ids" in data["flags"]


def test_invalid_duration_returns_error():
    unit = valid_learning_unit()
    unit["estimated_minutes"] = 30

    response = client.post("/validate-learning-unit", json=unit)
    data = response.json()

    assert response.status_code == 200
    assert data["valid"] is False
    assert data["severity"] == "error"
    assert "invalid_duration" in data["flags"]


def test_weak_outcome_returns_error():
    unit = valid_learning_unit()
    unit["outcome"] = "Too short"

    response = client.post("/validate-learning-unit", json=unit)
    data = response.json()

    assert response.status_code == 200
    assert data["valid"] is False
    assert data["severity"] == "error"
    assert "weak_outcome" in data["flags"]


def test_missing_exception_reason_returns_error():
    unit = valid_learning_unit()
    unit["exception_type"] = "accessibility"

    response = client.post("/validate-learning-unit", json=unit)
    data = response.json()

    assert response.status_code == 200
    assert data["valid"] is False
    assert data["severity"] == "error"
    assert "missing_exception_reason" in data["flags"]


def test_too_many_prerequisites_returns_error():
    unit = valid_learning_unit()
    unit["hard_prerequisite_ids"] = ["p1", "p2", "p3"]

    response = client.post("/validate-learning-unit", json=unit)
    data = response.json()

    assert response.status_code == 200
    assert data["valid"] is False
    assert data["severity"] == "error"
    assert "too_many_prerequisites" in data["flags"]