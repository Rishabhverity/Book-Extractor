from fastapi.testclient import TestClient

from main import app, review_unit


client = TestClient(app)


def valid_unit():
    return {
        "unit_id": "unit-001",
        "source_chapter_number": 1,
        "source_section_number": "1.1",
        "title": "Explain AI in daily life",
        "concept": "AI in daily life",
        "level": "K2",
        "outcome": "Explain the role of AI in daily life using common examples.",
        "estimated_minutes": 15,
        "source_locator": "pages 2-4",
        "validation_flags": [],
    }


def test_valid_learning_unit_generates_pass_report():
    response = client.post(
        "/generate-learning-unit-review-report",
        json={
            "book_title": "Introduction to AI",
            "learning_units": [valid_unit()],
        },
    )

    assert response.status_code == 200

    data = response.json()
    review = data["unit_reviews"][0]

    assert review["status"] == "ready"
    assert review["severity"] == "pass"
    assert review["quality_score"] == 100
    assert review["flags"] == []


def test_missing_source_locator_creates_warning():
    unit = valid_unit()
    unit.pop("source_locator")

    review = review_unit(unit)

    assert review["status"] == "needs_review"
    assert review["severity"] == "warning"
    assert "missing_source_locator" in review["flags"]
    assert review["quality_score"] == 90


def test_invalid_level_creates_error():
    unit = valid_unit()
    unit["level"] = "K9"

    review = review_unit(unit)

    assert review["status"] == "not_ready"
    assert review["severity"] == "error"
    assert "invalid_level" in review["flags"]
    assert review["quality_score"] == 70


def test_weak_outcome_creates_error():
    unit = valid_unit()
    unit["outcome"] = "Explain AI."

    review = review_unit(unit)

    assert review["status"] == "not_ready"
    assert review["severity"] == "error"
    assert "weak_outcome" in review["flags"]
    assert review["quality_score"] == 70


def test_duration_below_five_creates_error():
    unit = valid_unit()
    unit["estimated_minutes"] = 4

    review = review_unit(unit)

    assert review["status"] == "not_ready"
    assert review["severity"] == "error"
    assert "minutes_too_short" in review["flags"]
    assert review["quality_score"] == 70


def test_duration_above_twenty_five_creates_error():
    unit = valid_unit()
    unit["estimated_minutes"] = 26

    review = review_unit(unit)

    assert review["status"] == "not_ready"
    assert review["severity"] == "error"
    assert "minutes_too_long" in review["flags"]
    assert review["quality_score"] == 70


def test_duration_between_twenty_one_and_twenty_five_creates_warning():
    unit = valid_unit()
    unit["estimated_minutes"] = 23

    review = review_unit(unit)

    assert review["status"] == "needs_review"
    assert review["severity"] == "warning"
    assert "duration_range_not_ideal" in review["flags"]
    assert review["quality_score"] == 90


def test_existing_validation_flags_are_carried_forward():
    unit = valid_unit()
    unit["validation_flags"] = ["previous_module_warning"]

    review = review_unit(unit)

    assert "previous_module_warning" in review["flags"]
    assert review["status"] == "needs_review"
    assert review["severity"] == "warning"
    assert review["quality_score"] == 90


def test_summary_counts_are_correct():
    ready = valid_unit()

    warning = valid_unit()
    warning["unit_id"] = "unit-002"
    warning["title"] = "Describe machine learning"
    warning.pop("source_locator")

    error = valid_unit()
    error["unit_id"] = "unit-003"
    error["title"] = "Apply neural networks"
    error["level"] = "K9"

    response = client.post(
        "/generate-learning-unit-review-report",
        json={
            "book_title": "Introduction to AI",
            "learning_units": [ready, warning, error],
        },
    )

    assert response.status_code == 200

    summary = response.json()["review_summary"]

    assert summary["total_learning_units"] == 3
    assert summary["ready_units"] == 1
    assert summary["warning_units"] == 1
    assert summary["error_units"] == 1
    assert summary["missing_source_locator_count"] == 1
    assert summary["invalid_level_count"] == 1
    assert summary["weak_outcome_count"] == 0


def test_average_estimated_minutes_is_calculated_correctly():
    first = valid_unit()
    first["estimated_minutes"] = 10

    second = valid_unit()
    second["unit_id"] = "unit-002"
    second["estimated_minutes"] = 20

    third = valid_unit()
    third["unit_id"] = "unit-003"
    third["estimated_minutes"] = 15

    response = client.post(
        "/generate-learning-unit-review-report",
        json={
            "book_title": "Introduction to AI",
            "learning_units": [first, second, third],
        },
    )

    assert response.status_code == 200
    assert (
        response.json()["review_summary"]["average_estimated_minutes"]
        == 15
    )