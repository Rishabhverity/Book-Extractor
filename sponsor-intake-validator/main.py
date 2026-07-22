import re

from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="Sponsor Intake JSON Validator",
    description=(
        "Validates sponsor intake data"
    ),
    version="1.0.0",
)


VALID_PRIORITIES = {"low", "medium", "high", "critical"}

REQUIRED_SPONSOR_FIELDS = [
    "name",
    "organization",
    "department",
    "contact_name",
    "contact_email",
]

REQUIRED_BUSINESS_OUTCOME_FIELDS = [
    "title",
    "description",
    "success_metric",
    "priority",
    "target_audience",
]


def clean_text(value):
    if value is None:
        return ""

    return " ".join(str(value).strip().split())


def is_valid_email(email):
    email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return bool(re.match(email_pattern, email))


def validate_sponsor(sponsor):
    errors = []
    warnings = []
    flags = []
    recommendations = []

    if not isinstance(sponsor, dict):
        errors.append("Sponsor must be a JSON object.")
        flags.append("invalid_sponsor_format")
        recommendations.append(
            "Provide sponsor details as a JSON object."
        )

        return errors, warnings, flags, recommendations

    for field in REQUIRED_SPONSOR_FIELDS:
        value = clean_text(sponsor.get(field))

        if not value:
            errors.append(f"Sponsor field '{field}' is required.")
            flags.append(f"missing_sponsor_{field}")
            recommendations.append(
                f"Add the sponsor field '{field}'."
            )

    contact_email = clean_text(sponsor.get("contact_email"))

    if contact_email and not is_valid_email(contact_email):
        errors.append("Sponsor contact email is invalid.")
        flags.append("invalid_contact_email")
        recommendations.append(
            "Provide a valid sponsor contact email address."
        )

    return errors, warnings, flags, recommendations


def validate_business_outcome(outcome, outcome_number):
    errors = []
    warnings = []
    flags = []
    recommendations = []

    prefix = f"Business outcome {outcome_number}"

    if not isinstance(outcome, dict):
        errors.append(f"{prefix} must be a JSON object.")
        flags.append(f"business_outcome_{outcome_number}_invalid_format")
        recommendations.append(
            f"Provide {prefix.lower()} as a JSON object."
        )

        return errors, warnings, flags, recommendations

    for field in REQUIRED_BUSINESS_OUTCOME_FIELDS:
        value = clean_text(outcome.get(field))

        if not value:
            errors.append(f"{prefix} field '{field}' is required.")
            flags.append(
                f"business_outcome_{outcome_number}_missing_{field}"
            )
            recommendations.append(
                f"Add '{field}' to {prefix.lower()}."
            )

    title = clean_text(outcome.get("title"))
    description = clean_text(outcome.get("description"))
    success_metric = clean_text(outcome.get("success_metric"))
    priority = clean_text(outcome.get("priority")).lower()
    target_audience = clean_text(outcome.get("target_audience"))

    if title and len(title) < 5:
        warnings.append(f"{prefix} title is too short.")
        flags.append(
            f"business_outcome_{outcome_number}_weak_title"
        )
        recommendations.append(
            f"Make the title for {prefix.lower()} more descriptive."
        )

    if description and len(description) < 20:
        warnings.append(f"{prefix} description is too short.")
        flags.append(
            f"business_outcome_{outcome_number}_weak_description"
        )
        recommendations.append(
            f"Add more detail to the description for "
            f"{prefix.lower()}."
        )

    if success_metric and len(success_metric) < 5:
        warnings.append(
            f"{prefix} success metric is not descriptive enough."
        )
        flags.append(
            f"business_outcome_{outcome_number}_weak_success_metric"
        )
        recommendations.append(
            f"Provide a measurable success metric for "
            f"{prefix.lower()}."
        )

    if priority and priority not in VALID_PRIORITIES:
        errors.append(
            f"{prefix} priority must be one of: "
            f"{', '.join(sorted(VALID_PRIORITIES))}."
        )
        flags.append(
            f"business_outcome_{outcome_number}_invalid_priority"
        )
        recommendations.append(
            f"Use low, medium, high, or critical as the priority "
            f"for {prefix.lower()}."
        )

    if target_audience and len(target_audience) < 3:
        warnings.append(
            f"{prefix} target audience is not descriptive enough."
        )
        flags.append(
            f"business_outcome_{outcome_number}_weak_target_audience"
        )
        recommendations.append(
            f"Clearly identify the target audience for "
            f"{prefix.lower()}."
        )

    return errors, warnings, flags, recommendations


@app.get("/")
def home():
    return {
        "message": "Sponsor Intake JSON Validator is running.",
        "endpoint": "POST /validate-sponsor-intake",
    }


@app.post("/validate-sponsor-intake")
def validate_sponsor_intake(data: dict):
    if not isinstance(data, dict):
        raise HTTPException(
            status_code=400,
            detail="Request body must be a JSON object.",
        )

    all_errors = []
    all_warnings = []
    all_flags = []
    all_recommendations = []

    sponsor = data.get("sponsor")
    business_outcomes = data.get("business_outcomes")

    (
        sponsor_errors,
        sponsor_warnings,
        sponsor_flags,
        sponsor_recommendations,
    ) = validate_sponsor(sponsor)

    all_errors.extend(sponsor_errors)
    all_warnings.extend(sponsor_warnings)
    all_flags.extend(sponsor_flags)
    all_recommendations.extend(sponsor_recommendations)

    if business_outcomes is None:
        all_errors.append("Business outcomes are required.")
        all_flags.append("missing_business_outcomes")
        all_recommendations.append(
            "Add at least one business outcome."
        )
        business_outcomes = []

    elif not isinstance(business_outcomes, list):
        all_errors.append("Business outcomes must be a list.")
        all_flags.append("invalid_business_outcomes_format")
        all_recommendations.append(
            "Provide business outcomes as a JSON list."
        )
        business_outcomes = []

    elif len(business_outcomes) == 0:
        all_errors.append(
            "At least one business outcome is required."
        )
        all_flags.append("empty_business_outcomes")
        all_recommendations.append(
            "Add at least one business outcome."
        )

    for index, outcome in enumerate(business_outcomes, start=1):
        (
            outcome_errors,
            outcome_warnings,
            outcome_flags,
            outcome_recommendations,
        ) = validate_business_outcome(outcome, index)

        all_errors.extend(outcome_errors)
        all_warnings.extend(outcome_warnings)
        all_flags.extend(outcome_flags)
        all_recommendations.extend(outcome_recommendations)

    if all_errors:
        valid = False
        severity = "error"
    elif all_warnings:
        valid = True
        severity = "warning"
    else:
        valid = True
        severity = "pass"

    sponsor_present = (
        isinstance(sponsor, dict)
        and all(
            clean_text(sponsor.get(field))
            for field in REQUIRED_SPONSOR_FIELDS
        )
    )

    ready_for_import = (
        valid
        and severity == "pass"
        and sponsor_present
        and len(business_outcomes) > 0
    )

    return {
        "valid": valid,
        "severity": severity,
        "flags": list(dict.fromkeys(all_flags)),
        "recommendations": list(
            dict.fromkeys(all_recommendations)
        ),
        "summary": {
            "sponsor_present": sponsor_present,
            "business_outcome_count": len(business_outcomes),
            "ready_for_import": ready_for_import,
        },
    }