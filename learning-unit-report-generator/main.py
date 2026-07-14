
from typing import Any, Dict, Optional

from fastapi import FastAPI

app = FastAPI(title="Learning unit report generator")

valid_levels={"K1","K2","K3","K4","K5","K6"}

action_words={
    "explain",
    "create",
    "describe",
    "identify",
    "apply",
    "evaluate",
    "design",
    "analyze",
    "compare"
}


def clean_text(value: Any) -> str:
    if value is None:
        return ""

    # Remove extra spaces and line breaks.
    return " ".join(str(value).split()).strip()


def clean_integer(value: Any) -> Optional[int]:
    if value in [None, ""]:
        return None

    try:
        return int(value)
    except (ValueError, TypeError):
        return None

def review_unit(unit: Dict[str, Any]):
    errors = []
    warnings = []
    recommendations = []

    title=clean_text(unit.get("title"))
    concept=clean_text(unit.get("concept"))
    level=clean_text(unit.get("level")).upper()
    outcome=clean_text(unit.get("outcome"))
    source_locator=clean_text(unit.get("source_locator"))
    estimated_minutes=clean_integer(unit.get("estimated_minutes"))

    if not title:
        errors.append("missing_title")
        recommendations.append("Add a valid learning unit title.")

    if not concept:
        errors.append("missing_concept")
        recommendations.append("Add concept.")
    
    if level not in valid_levels:
        errors.append("invalid_level")
        recommendations.append("Add valid level.")
    
    if len(outcome)<20:
        errors.append("weak_outcome")
        recommendations.append("Write outcome of at least 20 chars.")

    if not source_locator:
        warnings.append("missing_source_locator")
        recommendations.append("Add valid source locator.")
    
    if estimated_minutes is None:
        errors.append("missing_estimated_minutes")
        recommendations.append("Add minutes.")
    elif estimated_minutes < 5:
        errors.append("minutes_too_short")
        recommendations.append("Increase duration.")
    elif estimated_minutes>25:
        errors.append("minutes_too_long")
        recommendations.append("Decrease duration.")
    elif estimated_minutes<10 or estimated_minutes>20:
        warnings.append("duration_range_not_ideal")
        recommendations.append("Ideal duration is between 10 and 20 minutes.")

    if title:
        first_word=title.split()[0].lower()
        if first_word not in action_words:
            warnings.append("title_missing_action_word")
            recommendations.append("Choose title from action words")

    existing_flags=unit.get("validation_flags") or []
    for flag in existing_flags:
        if flag not in errors and flag not in warnings:
            warnings.append(flag)

    quality_score=100
    quality_score-=len(errors)*30
    quality_score-=len(warnings)*10
    quality_score=max(quality_score,0)

    if errors:
        status="not_ready"
        severity="error"
    elif warnings:
        status="needs_review"
        severity="warning"
    else:
        status="ready"
        severity="pass"

    return{
        "unit_id":unit.get("unit_id"),
        "title":title,
        "status":status,
        "severity":severity,
        "errors":errors,
        "warnings":warnings,
        "quality_score":quality_score,
        "recommendations":recommendations,
        "flags":errors+warnings
    }



@app.post("/generate-learning-unit-review-report")
def generate_learning_unit_review_report(data: Dict[str, Any]):

    book_title = clean_text(data.get("book_title"))
    learning_units = data.get("learning_units") or []

    unit_reviews = []

    ready_units = 0
    warning_units = 0
    error_units = 0

    missing_source_locator_count = 0
    weak_outcome_count = 0
    invalid_level_count = 0

    total_minutes = 0
    units_with_minutes = 0

    for unit in learning_units:
        review = review_unit(unit)
        unit_reviews.append(review)

        if review["status"] == "ready":
            ready_units += 1

        elif review["status"] == "needs_review":
            warning_units += 1

        elif review["status"] == "not_ready":
            error_units += 1

        if "missing_source_locator" in review["flags"]:
            missing_source_locator_count += 1

        if "weak_outcome" in review["flags"]:
            weak_outcome_count += 1

        if "invalid_level" in review["flags"]:
            invalid_level_count += 1

        estimated_minutes = clean_integer(
            unit.get("estimated_minutes")
        )

        if estimated_minutes is not None:
            total_minutes += estimated_minutes
            units_with_minutes += 1

    if units_with_minutes > 0:
        average_estimated_minutes = (
            total_minutes / units_with_minutes
        )
    else:
        average_estimated_minutes = 0

    overall_recommendations = []

    if error_units > 0:
        overall_recommendations.append(
            f"Fix errors in {error_units} learning unit(s)."
        )

    if warning_units > 0:
        overall_recommendations.append(
            f"Review warnings in {warning_units} learning unit(s)."
        )


    return {
        "book_title": book_title,
        "review_summary": {
            "total_learning_units": len(learning_units),
            "ready_units": ready_units,
            "warning_units": warning_units,
            "error_units": error_units,
            "average_estimated_minutes": round(
                average_estimated_minutes,
                2
            ),
            "missing_source_locator_count": (
                missing_source_locator_count
            ),
            "weak_outcome_count": weak_outcome_count,
            "invalid_level_count": invalid_level_count
        },
        "unit_reviews": unit_reviews,
        "overall_recommendations": overall_recommendations
    }