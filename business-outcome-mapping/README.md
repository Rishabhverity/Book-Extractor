# Business Outcome to Learning Objective Mapper

A standalone FastAPI service that maps sponsor business outcomes to relevant learning objectives using deterministic keyword matching, domain concept overlap, and basic text similarity.

This service helps build the traceability chain:

```text
Sponsor → Business Outcome → Learning Objective → TRUC
```
---

## Features

* Accepts business outcomes and learning objectives as JSON.
* Compares every business outcome with every learning objective.
* Calculates a deterministic match score.
* Classifies matches as strong, moderate, or weak.
* Returns only strong and moderate matches.
* Provides a reason for every returned match.
* Handles unmatched business outcomes.
* Handles empty business outcome lists.
* Handles empty learning objective lists.
* Includes request validation.
* Includes pytest test cases.
* Runs as a standalone FastAPI application.

---

## Folder Structure

```text
business-outcome-mapping/
├── main.py
├── requirements.txt
├── sample_input.json
├── README.md

```

---

## Matching Logic

The mapper uses three deterministic scoring methods:

1. Keyword overlap
2. Shared domain concepts
3. Text similarity using Python `difflib.SequenceMatcher`

The final score is calculated using:

```text
45% keyword overlap
45% domain concept overlap
10% text similarity
```

### Match Types

| Match Score          | Match Type |
| -------------------- | ---------- |
| `>= 0.80`            | Strong     |
| `>= 0.60 and < 0.80` | Moderate   |
| `< 0.60`             | Weak       |

Weak matches are not included in the final `matched_learning_objectives` list.

---

## Installation

### 1. Clone the repository

```bash
cd business-outcome-mapping
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the virtual environment

On macOS or Linux:

```bash
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

---

## Run the API

Run the application using:

```bash
python -m uvicorn main:app --reload
```

Using `python -m uvicorn` ensures that Uvicorn runs from the active virtual environment.

The API will be available at:

```text
http://127.0.0.1:8000
```

Swagger documentation will be available at:

```text
http://127.0.0.1:8000/docs
```

---

## Sample Input

```json
{
  "business_outcomes": [
    {
      "business_outcome_id": "BO-001",
      "title": "Reduce customer support handling time",
      "description": "Use AI agents to reduce average customer support resolution time.",
      "success_metric": "Reduce AHT by 20%"
    }
  ],
  "learning_objectives": [
    {
      "lo_id": "LO-001",
      "text": "Explain how AI agents can automate customer support workflows."
    },
    {
      "lo_id": "LO-002",
      "text": "Configure an agent workflow that uses tools to resolve support tickets."
    }
  ]
}
```

---

## Sample Output

```json
{
  "mappings": [
    {
      "business_outcome_id": "BO-001",
      "matched_learning_objectives": [
        {
          "lo_id": "LO-001",
          "match_type": "moderate",
          "match_score": 0.74,
          "reason": "The learning objective supports related concepts including ai agent, customer support."
        },
        {
          "lo_id": "LO-002",
          "match_type": "moderate",
          "match_score": 0.68,
          "reason": "The learning objective supports related concepts including ai agent, customer support."
        }
      ]
    }
  ],
  "summary": {
    "total_business_outcomes": 1,
    "total_learning_objectives": 2,
    "mapped_business_outcomes": 1,
    "unmapped_business_outcomes": 0
  }
}
```

The exact score depends on the number of shared keywords, shared domain concepts, and text similarity.

---

## Tech Stack

* Python
* FastAPI
* Uvicorn
* pytest
* Python `difflib`
* Regular expressions
* Basic keyword overlap
* Deterministic domain matching
