import json
import os
import re

import pandas as pd


SUPPORTED_FORMATS = {"json", "csv", "excel"}


def create_safe_book_name(book_title):
    """
    Convert a book title into a safe file name.

    Example:
    Introduction to AI! -> introduction_to_ai
    """

    safe_name = book_title.lower().strip()

    # Replace spaces with underscores
    safe_name = re.sub(r"\s+", "_", safe_name)

    # Remove special characters
    safe_name = re.sub(r"[^a-z0-9_]", "", safe_name)

    # Remove repeated underscores
    safe_name = re.sub(r"_+", "_", safe_name)

    # Remove underscores from the start and end
    safe_name = safe_name.strip("_")

    if not safe_name:
        safe_name = "learning_units"

    return safe_name


def convert_list_to_text(value):
    """
    Convert a list into readable text for CSV and Excel.

    Example:
    ["missing_source", "weak_outcome"]
    becomes:
    "missing_source; weak_outcome"
    """

    if isinstance(value, list):
        return "; ".join(str(item) for item in value)

    if value is None:
        return ""

    return str(value)


def prepare_learning_unit_rows(book_title, learning_units):
    """
    Convert learning units into rows suitable for CSV and Excel.
    """

    rows = []

    for unit in learning_units:
        row = {
            "unit_id": unit.get("unit_id", ""),
            "book_title": book_title,
            "source_chapter_number": unit.get(
                "source_chapter_number",
                "",
            ),
            "source_section_number": unit.get(
                "source_section_number",
                "",
            ),
            "title": unit.get("title", ""),
            "concept": unit.get("concept", ""),
            "level": unit.get("level", ""),
            "outcome": unit.get("outcome", ""),
            "estimated_minutes": unit.get(
                "estimated_minutes",
                "",
            ),
            "source_locator": unit.get(
                "source_locator",
                "",
            ),
            "validation_flags": convert_list_to_text(
                unit.get("validation_flags", [])
            ),
        }

        rows.append(row)

    return rows


def prepare_review_rows(review_report):
    """
    Convert the review report into rows suitable for Excel.
    """

    rows = []

    if not review_report:
        return rows

    unit_reviews = review_report.get("unit_reviews", [])

    for review in unit_reviews:
        row = {
            "unit_id": review.get("unit_id", ""),
            "status": review.get("status", ""),
            "severity": review.get("severity", ""),
            "quality_score": review.get(
                "quality_score",
                "",
            ),
            "flags": convert_list_to_text(
                review.get("flags", [])
            ),
            "recommendations": convert_list_to_text(
                review.get("recommendations", [])
            ),
        }

        rows.append(row)

    return rows


def create_summary(book_title, learning_units, review_report):
    """
    Build the summary returned by the endpoint and used in Excel.
    """

    total_learning_units = len(learning_units)

    if review_report:
        review_summary = review_report.get(
            "review_summary",
            {},
        )
    else:
        review_summary = {}

    summary = {
        "total_learning_units": review_summary.get(
            "total_learning_units",
            total_learning_units,
        ),
        "ready_units": review_summary.get(
            "ready_units",
            0,
        ),
        "warning_units": review_summary.get(
            "warning_units",
            0,
        ),
        "error_units": review_summary.get(
            "error_units",
            0,
        ),
    }

    return summary


def export_json(data, file_path):
    """
    Save the complete input as a JSON file.
    """

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False,
        )


def export_csv(book_title, learning_units, file_path):
    """
    Export learning units into a CSV file.
    """

    learning_unit_rows = prepare_learning_unit_rows(
        book_title,
        learning_units,
    )

    dataframe = pd.DataFrame(
        learning_unit_rows,
        columns=[
            "unit_id",
            "book_title",
            "source_chapter_number",
            "source_section_number",
            "title",
            "concept",
            "level",
            "outcome",
            "estimated_minutes",
            "source_locator",
            "validation_flags",
        ],
    )

    dataframe.to_csv(
        file_path,
        index=False,
        encoding="utf-8",
    )


def export_excel(
    book_title,
    learning_units,
    review_report,
    summary,
    file_path,
):
    """
    Create an Excel file with three sheets:
    1. Learning Units
    2. Review Report
    3. Summary
    """

    learning_unit_rows = prepare_learning_unit_rows(
        book_title,
        learning_units,
    )

    review_rows = prepare_review_rows(review_report)

    summary_row = {
        "book_title": book_title,
        "total_learning_units": summary["total_learning_units"],
        "ready_units": summary["ready_units"],
        "warning_units": summary["warning_units"],
        "error_units": summary["error_units"],
    }

    learning_units_dataframe = pd.DataFrame(
        learning_unit_rows,
        columns=[
            "unit_id",
            "book_title",
            "source_chapter_number",
            "source_section_number",
            "title",
            "concept",
            "level",
            "outcome",
            "estimated_minutes",
            "source_locator",
            "validation_flags",
        ],
    )

    review_dataframe = pd.DataFrame(
        review_rows,
        columns=[
            "unit_id",
            "status",
            "severity",
            "quality_score",
            "flags",
            "recommendations",
        ],
    )

    summary_dataframe = pd.DataFrame(
        [summary_row],
        columns=[
            "book_title",
            "total_learning_units",
            "ready_units",
            "warning_units",
            "error_units",
        ],
    )

    with pd.ExcelWriter(
        file_path,
        engine="openpyxl",
    ) as writer:
        learning_units_dataframe.to_excel(
            writer,
            sheet_name="Learning Units",
            index=False,
        )

        review_dataframe.to_excel(
            writer,
            sheet_name="Review Report",
            index=False,
        )

        summary_dataframe.to_excel(
            writer,
            sheet_name="Summary",
            index=False,
        )


def export_learning_units(data, output_folder="outputs"):
    """
    Main export function.

    It validates the input, creates the file,
    and returns the response information.
    """

    book_title = str(
        data.get("book_title", "")
    ).strip()

    learning_units = data.get("learning_units", [])

    review_report = data.get("review_report")

    export_format = str(
        data.get("export_format", "")
    ).lower().strip()

    if not book_title:
        raise ValueError("book_title is required.")

    if not isinstance(learning_units, list):
        raise ValueError(
            "learning_units must be a list."
        )

    if len(learning_units) == 0:
        raise ValueError(
            "learning_units cannot be empty."
        )

    if export_format not in SUPPORTED_FORMATS:
        raise ValueError(
            "Invalid export format. "
            "Supported formats are json, csv, and excel."
        )

    os.makedirs(
        output_folder,
        exist_ok=True,
    )

    safe_book_name = create_safe_book_name(
        book_title
    )

    extension_mapping = {
        "json": "json",
        "csv": "csv",
        "excel": "xlsx",
    }

    extension = extension_mapping[export_format]

    file_name = (
        f"{safe_book_name}_learning_units."
        f"{extension}"
    )

    file_path = os.path.join(
        output_folder,
        file_name,
    )

    summary = create_summary(
        book_title,
        learning_units,
        review_report,
    )

    if export_format == "json":
        export_json(
            data,
            file_path,
        )

    elif export_format == "csv":
        export_csv(
            book_title,
            learning_units,
            file_path,
        )

    elif export_format == "excel":
        export_excel(
            book_title,
            learning_units,
            review_report,
            summary,
            file_path,
        )

    message = "Learning units exported successfully."

    if not review_report:
        message += (
            " Warning: review report was not provided."
        )

    response = {
        "exported": True,
        "export_format": export_format,
        "file_name": file_name,
        "summary": summary,
        "message": message,
    }

    return response