from datetime import datetime, timezone
import hashlib
import json

from fastapi import FastAPI, HTTPException
from typing import Any, Dict


app = FastAPI(
    title="Learning Unit Approval Pack API",
    description="Separates reviewed learning units into approval groups.",
    version="1.0.0",
)


PACKAGE_VERSION = "1.0"


def clean_text(value):
    if value is None:
        return ""

    return str(value).strip().lower()


def classify_unit(unit):
    status = clean_text(unit.get("status"))
    severity = clean_text(unit.get("severity"))

    if severity == "error":
        return "rejected"

    if status in ["error", "rejected", "not_ready", "not-ready"]:
        return "rejected"

    if severity == "warning":
        return "warning"

    if status in ["warning", "needs_review", "needs-review"]:
        return "warning"

    if status == "ready" and severity in ["pass", "none"]:
        return "approved"

    return "rejected"


def generate_checksum(
    book_title,
    source_file_name,
    approved_units,
    warning_units,
    rejected_units,
):
    checksum_data = {
        "book_title": book_title,
        "source_file_name": source_file_name,
        "package_version": PACKAGE_VERSION,
        "approved_units": approved_units,
        "warning_units": warning_units,
        "rejected_units": rejected_units,
    }

    checksum_text = json.dumps(
        checksum_data,
        sort_keys=True,
        separators=(",", ":"),
    )

    return hashlib.sha256(
        checksum_text.encode("utf-8")
    ).hexdigest()


@app.post("/generate-approval-pack")
def generate_approval_pack(data: Dict[str, Any]):
    learning_units = data.get("learning_units")

    if learning_units is None:
        raise HTTPException(
            status_code=400,
            detail="learning_units is required",
        )

    if not isinstance(learning_units, list):
        raise HTTPException(
            status_code=400,
            detail="learning_units must be a list",
        )

    if len(learning_units) == 0:
        raise HTTPException(
            status_code=400,
            detail="learning_units cannot be empty",
        )

    include_warning_units = data.get(
        "include_warning_units",
        False,
    )

    if not isinstance(include_warning_units, bool):
        raise HTTPException(
            status_code=400,
            detail="include_warning_units must be true or false",
        )

    approved_units = []
    warning_units = []
    rejected_units = []

    for unit in learning_units:
        classification = classify_unit(unit)

        if classification == "approved":
            approved_units.append(unit)

        elif classification == "warning":
            if include_warning_units:
                approved_units.append(unit)
            else:
                warning_units.append(unit)

        else:
            rejected_units.append(unit)

    book_title = data.get("book_title", "")
    source_file_name = data.get("source_file_name", "")

    checksum = generate_checksum(
        book_title,
        source_file_name,
        approved_units,
        warning_units,
        rejected_units,
    )

    import_manifest = {
        "book_title": book_title,
        "source_file_name": source_file_name,
        "package_version": PACKAGE_VERSION,
        "total_units": len(learning_units),
        "approved_count": len(approved_units),
        "warning_count": len(warning_units),
        "rejected_count": len(rejected_units),
        "generated_at": datetime.now(timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z"),
        "checksum": checksum,
    }

    return {
        "approved_units": approved_units,
        "warning_units": warning_units,
        "rejected_units": rejected_units,
        "import_manifest": import_manifest,
    }