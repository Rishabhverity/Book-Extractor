import re
from difflib import SequenceMatcher

from fastapi import FastAPI, HTTPException


app = FastAPI(
    title="Business Outcome to Learning Objective Mapper",
    description=(
        "Maps sponsor business outcomes to learning objectives using "
        "deterministic keyword and domain matching."
    ),
    version="1.0.0",
)


STRONG_MATCH_THRESHOLD = 0.80
MODERATE_MATCH_THRESHOLD = 0.60


STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "both",
    "by",
    "can",
    "for",
    "from",
    "how",
    "in",
    "into",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "their",
    "this",
    "through",
    "to",
    "use",
    "uses",
    "using",
    "with",
}


DOMAIN_GROUPS = {
    "ai agent": {
        "ai",
        "agent",
        "automate",
    },
    "customer support": {
        "customer",
        "support",
        "ticket",
        "resolve",
        "handling",
        "service",
    },
    "workflow": {
        "workflow",
        "process",
        "tool",
        "configure",
    },
    "performance improvement": {
        "reduce",
        "increase",
        "improve",
        "decrease",
        "faster",
        "efficiency",
        "efficient",
        "time",
        "aht",
    },
}


def clean_text(text):
    """
    Convert text to lowercase and remove punctuation.
    """
    if text is None:
        return ""

    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    return " ".join(text.split())


def normalize_word(word):
    """
    Convert related word forms into one common form.
    """
    word_mappings = {
        "agents": "agent",
        "customers": "customer",
        "tickets": "ticket",
        "workflows": "workflow",
        "processes": "process",
        "tools": "tool",

        "automated": "automate",
        "automation": "automate",
        "automating": "automate",

        "resolves": "resolve",
        "resolved": "resolve",
        "resolving": "resolve",
        "resolution": "resolve",

        "configured": "configure",
        "configuring": "configure",
        "configuration": "configure",

        "improved": "improve",
        "improving": "improve",

        "reduced": "reduce",
        "reducing": "reduce",
    }

    return word_mappings.get(word, word)


def extract_keywords(text):
    """
    Extract meaningful keywords from text.
    """
    cleaned_text = clean_text(text)

    keywords = set()

    for word in cleaned_text.split():
        normalized_word = normalize_word(word)

        if (
            normalized_word not in STOP_WORDS
            and len(normalized_word) > 1
        ):
            keywords.add(normalized_word)

    return keywords


def get_domain_concepts(keywords):
    """
    Identify domain concepts represented by the keywords.
    """
    concepts = set()

    for concept_name, concept_words in DOMAIN_GROUPS.items():
        if keywords.intersection(concept_words):
            concepts.add(concept_name)

    return concepts


def calculate_keyword_score(bo_keywords, lo_keywords):
    """
    Calculate how many LO keywords also appear in the BO.
    """
    if not bo_keywords or not lo_keywords:
        return 0.0

    shared_keywords = bo_keywords.intersection(lo_keywords)

    return len(shared_keywords) / len(lo_keywords)


def calculate_domain_score(bo_keywords, lo_keywords):
    """
    Calculate how many LO domain concepts also appear in the BO.
    """
    bo_concepts = get_domain_concepts(bo_keywords)
    lo_concepts = get_domain_concepts(lo_keywords)

    if not bo_concepts or not lo_concepts:
        return 0.0

    shared_concepts = bo_concepts.intersection(lo_concepts)

    return len(shared_concepts) / len(lo_concepts)


def calculate_text_similarity(bo_text, lo_text):
    """
    Calculate character-level similarity using difflib.
    """
    cleaned_bo_text = clean_text(bo_text)
    cleaned_lo_text = clean_text(lo_text)

    if not cleaned_bo_text or not cleaned_lo_text:
        return 0.0

    return SequenceMatcher(
        None,
        cleaned_bo_text,
        cleaned_lo_text,
    ).ratio()


def calculate_match_score(bo_text, lo_text):
    """
    Calculate the final deterministic match score.

    Weighting:
    - 45% keyword overlap
    - 45% domain concept overlap
    - 10% text similarity
    """
    bo_keywords = extract_keywords(bo_text)
    lo_keywords = extract_keywords(lo_text)

    keyword_score = calculate_keyword_score(
        bo_keywords,
        lo_keywords,
    )

    domain_score = calculate_domain_score(
        bo_keywords,
        lo_keywords,
    )

    text_similarity = calculate_text_similarity(
        bo_text,
        lo_text,
    )

    shared_keywords = bo_keywords.intersection(lo_keywords)

    shared_concepts = get_domain_concepts(
        bo_keywords
    ).intersection(
        get_domain_concepts(lo_keywords)
    )

    final_score = (
        keyword_score * 0.45
        + domain_score * 0.45
        + text_similarity * 0.10
    )

    if len(shared_keywords) >= 3:
        final_score += 0.08

    if len(shared_concepts) >= 2:
        final_score += 0.08

    return round(min(final_score, 1.0), 2)


def get_match_type(match_score):
    """
    Convert a score into strong, moderate, or weak.
    """
    if match_score >= STRONG_MATCH_THRESHOLD:
        return "strong"

    if match_score >= MODERATE_MATCH_THRESHOLD:
        return "moderate"

    return "weak"


def build_match_reason(bo_text, lo_text, match_type):
    """
    Create a deterministic explanation for the match.
    """
    bo_keywords = extract_keywords(bo_text)
    lo_keywords = extract_keywords(lo_text)

    shared_keywords = sorted(
        bo_keywords.intersection(lo_keywords)
    )

    shared_concepts = sorted(
        get_domain_concepts(bo_keywords).intersection(
            get_domain_concepts(lo_keywords)
        )
    )

    if match_type == "strong":
        if shared_concepts:
            return (
                "Strong overlap in shared concepts including "
                + ", ".join(shared_concepts)
                + "."
            )

        return (
            "The learning objective closely supports "
            "the business outcome."
        )

    if match_type == "moderate":
        if shared_concepts:
            return (
                "The learning objective supports related concepts including "
                + ", ".join(shared_concepts)
                + "."
            )

        if shared_keywords:
            return (
                "The business outcome and learning objective share terms "
                "including "
                + ", ".join(shared_keywords[:4])
                + "."
            )

        return (
            "The learning objective provides partial support "
            "for the business outcome."
        )

    return (
        "There are not enough shared meaningful terms "
        "or domain concepts."
    )


def validate_request(data):
    """
    Validate the overall request body.
    """
    if not isinstance(data, dict):
        raise HTTPException(
            status_code=400,
            detail="Request body must be a JSON object.",
        )

    if "business_outcomes" not in data:
        raise HTTPException(
            status_code=400,
            detail="business_outcomes is required.",
        )

    if "learning_objectives" not in data:
        raise HTTPException(
            status_code=400,
            detail="learning_objectives is required.",
        )

    if not isinstance(data["business_outcomes"], list):
        raise HTTPException(
            status_code=400,
            detail="business_outcomes must be a list.",
        )

    if not isinstance(data["learning_objectives"], list):
        raise HTTPException(
            status_code=400,
            detail="learning_objectives must be a list.",
        )


def validate_business_outcome(business_outcome, index):
    """
    Validate one business outcome.
    """
    if not isinstance(business_outcome, dict):
        raise HTTPException(
            status_code=400,
            detail=(
                f"Business outcome at index {index} "
                "must be an object."
            ),
        )

    if not business_outcome.get("business_outcome_id"):
        raise HTTPException(
            status_code=400,
            detail=(
                f"business_outcome_id is required for "
                f"business outcome at index {index}."
            ),
        )

    if not business_outcome.get("title"):
        raise HTTPException(
            status_code=400,
            detail=(
                f"title is required for business outcome "
                f"at index {index}."
            ),
        )


def validate_learning_objective(learning_objective, index):
    """
    Validate one learning objective.
    """
    if not isinstance(learning_objective, dict):
        raise HTTPException(
            status_code=400,
            detail=(
                f"Learning objective at index {index} "
                "must be an object."
            ),
        )

    if not learning_objective.get("lo_id"):
        raise HTTPException(
            status_code=400,
            detail=(
                f"lo_id is required for learning objective "
                f"at index {index}."
            ),
        )

    if not learning_objective.get("text"):
        raise HTTPException(
            status_code=400,
            detail=(
                f"text is required for learning objective "
                f"at index {index}."
            ),
        )


def combine_business_outcome_text(business_outcome):
    """
    Combine all relevant BO fields into one string.
    """
    title = str(business_outcome.get("title", ""))
    description = str(
        business_outcome.get("description", "")
    )
    success_metric = str(
        business_outcome.get("success_metric", "")
    )

    return f"{title} {description} {success_metric}".strip()


@app.get("/")
def health_check():
    return {
        "message": (
            "Business Outcome to Learning Objective Mapper is running."
        )
    }


@app.post("/map-business-outcomes-to-los")
def map_business_outcomes_to_los(data: dict):
    validate_request(data)

    business_outcomes = data["business_outcomes"]
    learning_objectives = data["learning_objectives"]

    for index, business_outcome in enumerate(business_outcomes):
        validate_business_outcome(
            business_outcome,
            index,
        )

    for index, learning_objective in enumerate(
        learning_objectives
    ):
        validate_learning_objective(
            learning_objective,
            index,
        )

    mappings = []
    mapped_business_outcomes = 0

    for business_outcome in business_outcomes:
        business_outcome_text = combine_business_outcome_text(
            business_outcome
        )

        matched_learning_objectives = []

        for learning_objective in learning_objectives:
            learning_objective_text = learning_objective["text"]

            match_score = calculate_match_score(
                business_outcome_text,
                learning_objective_text,
            )

            match_type = get_match_type(match_score)

            print(
                learning_objective["lo_id"],
                "score:",
                match_score,
                "type:",
                match_type,
            )

            # Only strong and moderate matches are returned.
            if match_type == "weak":
                continue

            reason = build_match_reason(
                business_outcome_text,
                learning_objective_text,
                match_type,
            )

            matched_learning_objectives.append(
                {
                    "lo_id": learning_objective["lo_id"],
                    "match_type": match_type,
                    "match_score": match_score,
                    "reason": reason,
                }
            )

        matched_learning_objectives.sort(
            key=lambda match: match["match_score"],
            reverse=True,
        )

        if matched_learning_objectives:
            mapped_business_outcomes += 1

        mappings.append(
            {
                "business_outcome_id": business_outcome[
                    "business_outcome_id"
                ],
                "matched_learning_objectives": (
                    matched_learning_objectives
                ),
            }
        )

    return {
        "mappings": mappings,
        "summary": {
            "total_business_outcomes": len(
                business_outcomes
            ),
            "total_learning_objectives": len(
                learning_objectives
            ),
            "mapped_business_outcomes": (
                mapped_business_outcomes
            ),
            "unmapped_business_outcomes": (
                len(business_outcomes)
                - mapped_business_outcomes
            ),
        },
    }