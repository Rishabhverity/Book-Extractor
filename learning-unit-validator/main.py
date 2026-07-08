from fastapi import FastAPI
from typing import Any,Dict

app=FastAPI(title="Learning Unit Validator")
@app.post("/validate-learning-unit")

def validate_learning_unit(unit:Dict[str,Any]):
    valid_levels={"K1","K2","K3","K4","K5","K6"}
    required_fields=[
        "title",
        "concept",
        "level",
        "outcome",
        "estimated_minutes",
    ]
    errors=[]
    warnings=[]
    recommendations=[]

    for field in required_fields:
        if field not in unit or unit[field] in [None,""]:
            errors.append(f"missing_{field}")
            recommendations.append(f"Add a value for_{field}")

    level=unit.get("level")
    if level is not None and level not in valid_levels:
        errors.append("invalid_level")
        recommendations.append("Use K1,K2,K3,K4,K5,K6")

    outcome=unit.get("outcome")
    if outcome is not None and len(str(outcome).strip())<20:
        errors.append("weak_outcome")
        recommendations.append("Make outcome length at least 20 characters")
    
    estimated_minutes=unit.get("estimated_minutes")
    if estimated_minutes is not None:
        try:
            minutes=int(estimated_minutes)
            if minutes<5 or minutes>25:
                errors.append("invalid_duration")
                recommendations.append("minutes should be between 5 and 25")
            elif minutes<10 or minutes>20:
                warnings.append("duration_outside_recommended_range")
                recommendations.append("duration should be between 10 and 20 minutes")
        except (ValueError,TypeError):
            errors.append("invalid_estimated_minutes")
            recommendations.append("Estimated minutes should be an integer")
        
    source_ids=unit.get("source_ids")
    if not source_ids:
        warnings.append("missing_source_ids")
        recommendations.append("Add source ID")

    exception_type=unit.get("exception_type")
    exception_reason=unit.get("exception_reason")
    if exception_type and not exception_reason:
        errors.append("missing_exception_reason")
        recommendations.append("Add exception reason when exception type is given")

    hard_prerequisites_ids=unit.get("hard_prerequisite_ids") or []
    if len(hard_prerequisites_ids)>2:
        errors.append("too_many_prerequisites")
        recommendations.append("Use at most 2 pre_requisites")
    
    flags=errors+warnings

    if errors:
        severity="error"
    elif warnings:
        severity="warning"
    else:
        severity="none"
    return{
        "valid":len(errors)==0,
        "severity":severity,
        "flags":flags,
        "recommendations":recommendations
    }




