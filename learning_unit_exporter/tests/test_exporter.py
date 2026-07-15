import json
import os
import sys

import openpyxl
from fastapi.testclient import TestClient


PROJECT_FOLDER = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.insert(
    0,
    PROJECT_FOLDER,
)

from app import app
from learning_unit_exporter import create_safe_book_name


client = TestClient(app)


def valid_export_data(export_format="json"):
    return {
        "book_title": "Introduction to AI",
        "learning_units": [
            {
                "unit_id": "unit-001",
                "source_chapter_number": 1,
                "source_section_number": "1.1",
                "title": "Explain AI in daily life",
                "concept": "AI in daily life",
                "level": "K2",
                "outcome": (
                    "Explain the role of AI in daily life "
                    "using common examples."
                ),
                "estimated_minutes": 15,
                "source_locator": "pages 2-4",
                "validation_flags": [],
            }
        ],
        "review_report": {
            "review_summary": {
                "total_learning_units": 1,
                "ready_units": 1,
                "warning_units": 0,
                "error_units": 0,
            },
            "unit_reviews": [
                {
                    "unit_id": "unit-001",
                    "status": "ready",
                    "severity": "pass",
                    "quality_score": 100,
                    "flags": [],
                    "recommendations": [],
                }
            ],
        },
        "export_format": export_format,
    }


def remove_test_file(file_name):
    file_path = os.path.join(
        "outputs",
        file_name,
    )

    if os.path.exists(file_path):
        os.remove(file_path)


def test_valid_json_export_creates_file():
    data = valid_export_data("json")

    response = client.post(
        "/export-learning-units",
        json=data,
    )

    result = response.json()

    assert response.status_code == 200
    assert result["exported"] is True
    assert result["export_format"] == "json"

    file_path = os.path.join(
        "outputs",
        result["file_name"],
    )

    assert os.path.exists(file_path)

    with open(
        file_path,
        "r",
        encoding="utf-8",
    ) as file:
        exported_data = json.load(file)

    assert exported_data["book_title"] == (
        "Introduction to AI"
    )

    remove_test_file(result["file_name"])


def test_valid_csv_export_creates_file():
    data = valid_export_data("csv")

    response = client.post(
        "/export-learning-units",
        json=data,
    )

    result = response.json()

    assert response.status_code == 200
    assert result["exported"] is True
    assert result["export_format"] == "csv"

    file_path = os.path.join(
        "outputs",
        result["file_name"],
    )

    assert os.path.exists(file_path)

    remove_test_file(result["file_name"])


def test_valid_excel_export_creates_file():
    data = valid_export_data("excel")

    response = client.post(
        "/export-learning-units",
        json=data,
    )

    result = response.json()

    assert response.status_code == 200
    assert result["exported"] is True
    assert result["export_format"] == "excel"

    file_path = os.path.join(
        "outputs",
        result["file_name"],
    )

    assert os.path.exists(file_path)

    remove_test_file(result["file_name"])


def test_invalid_export_format_returns_error():
    data = valid_export_data("pdf")

    response = client.post(
        "/export-learning-units",
        json=data,
    )

    result = response.json()

    assert response.status_code == 400
    assert "Invalid export format" in result["detail"]


def test_empty_learning_units_returns_error():
    data = valid_export_data("json")
    data["learning_units"] = []

    response = client.post(
        "/export-learning-units",
        json=data,
    )

    result = response.json()

    assert response.status_code == 400
    assert result["detail"] == (
        "learning_units cannot be empty."
    )


def test_missing_review_report_still_exports():
    data = valid_export_data("excel")
    data.pop("review_report")

    response = client.post(
        "/export-learning-units",
        json=data,
    )

    result = response.json()

    assert response.status_code == 200
    assert result["exported"] is True
    assert "Warning" in result["message"]

    remove_test_file(result["file_name"])


def test_file_name_generated_from_book_title():
    data = valid_export_data("json")

    response = client.post(
        "/export-learning-units",
        json=data,
    )

    result = response.json()

    assert result["file_name"] == (
        "introduction_to_ai_learning_units.json"
    )

    remove_test_file(result["file_name"])


def test_special_characters_removed_from_file_name():
    safe_name = create_safe_book_name(
        "Introduction to AI! @2026"
    )

    assert safe_name == (
        "introduction_to_ai_2026"
    )

    assert "!" not in safe_name
    assert "@" not in safe_name


def test_excel_contains_three_required_sheets():
    data = valid_export_data("excel")

    response = client.post(
        "/export-learning-units",
        json=data,
    )

    result = response.json()

    file_path = os.path.join(
        "outputs",
        result["file_name"],
    )

    workbook = openpyxl.load_workbook(file_path)

    assert "Learning Units" in workbook.sheetnames
    assert "Review Report" in workbook.sheetnames
    assert "Summary" in workbook.sheetnames

    remove_test_file(result["file_name"])


def test_response_contains_required_fields():
    data = valid_export_data("json")

    response = client.post(
        "/export-learning-units",
        json=data,
    )

    result = response.json()

    assert "exported" in result
    assert "export_format" in result
    assert "file_name" in result
    assert "summary" in result
    assert "message" in result

    remove_test_file(result["file_name"])