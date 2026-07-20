# Learning Unit Approval Pack Generator

The API separates learning units into:

- Approved learning units
- Warning learning units requiring reviewer approval
- Rejected/error learning units
- Import manifest containing package metadata and checksum

---

## Features

- Accepts reviewed learning units as JSON
- Separates ready/pass units into approved units
- Separates warning units for manual review
- Optionally includes warning units in approved units
- Rejects error or not-ready units
- Generates an import manifest
- Generates a SHA-256 checksum
- Returns clear validation errors for invalid input
- Includes automated pytest test cases

---

## Project Structure

```
learning-unit-approval-pack/
│
├── main.py
├── requirements.txt
├── sample_input.json
├── README.md
│
└── tests/
    └── test_approval_pack.py
```

---

## Requirements

- Python 3.10+
- FastAPI
- Uvicorn
- Pytest
- HTTPX

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Running the API

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

The API will be available at:

```
http://127.0.0.1:8000
```

Swagger documentation:

```
http://127.0.0.1:8000/docs
```

---

## Endpoint

### POST

```
/generate-approval-pack
```

---

## Sample Request

```json
{
  "book_title": "Introduction to Agentic AI",
  "source_file_name": "agentic_ai_learning_units.xlsx",
  "include_warning_units": false,
  "learning_units": [
    {
      "unit_id": "LU-001",
      "title": "Explain Agentic AI",
      "concept": "Agentic AI",
      "level": "K2",
      "outcome": "Explain what Agentic AI means and how it differs from normal GenAI.",
      "estimated_minutes": 15,
      "status": "ready",
      "severity": "pass",
      "quality_score": 90
    },
    {
      "unit_id": "LU-002",
      "title": "Configure Agent Memory",
      "concept": "Agent Memory",
      "level": "K3",
      "outcome": "Configure memory for a simple multi-step agent workflow.",
      "estimated_minutes": 20,
      "status": "needs_review",
      "severity": "warning",
      "quality_score": 72
    }
  ]
}
```

---

## Sample Response

```json
{
  "approved_units": [],
  "warning_units": [],
  "rejected_units": [],
  "import_manifest": {
    "book_title": "Introduction to Agentic AI",
    "source_file_name": "agentic_ai_learning_units.xlsx",
    "package_version": "1.0",
    "total_units": 2,
    "approved_count": 1,
    "warning_count": 1,
    "rejected_count": 0,
    "generated_at": "2026-07-20T12:00:00Z",
    "checksum": "generated-sha256-checksum"
  }
}
```

---

## Classification Rules

| Unit Status | Result |
|------------|--------|
| Ready + Pass | Approved Units |
| Warning | Warning Units |
| Warning + include_warning_units = true | Approved Units |
| Error | Rejected Units |
| Not Ready | Rejected Units |

---

## Import Manifest

Each approval package includes an import manifest containing:

- Book title
- Source file name
- Package version
- Total learning units
- Approved unit count
- Warning unit count
- Rejected unit count
- Generated timestamp
- SHA-256 checksum

---

## Running Tests

Execute all tests:

```bash
python -m pytest -v
```

The tests verify:

- Approved unit generation
- Warning unit separation
- Optional inclusion of warning units
- Rejected unit generation
- Manifest counts
- Checksum generation
- Empty input validation
- Invalid request validation

---

## Tech Stack Used

- Python
- FastAPI
- Uvicorn
- Pytest
- HTTPX
- hashlib (SHA-256)
- JSON
