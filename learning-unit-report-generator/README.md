# Learning Unit Review Report Generator

## Overview

The Learning Unit Review Report Generator is a standalone FastAPI service that reviews generated learning units and produces a structured report indicating whether each unit is complete, useful, and ready for further review.

The service validates each learning unit, assigns a quality score, identifies warnings and errors, and generates an overall summary for the entire book.

---

## Features

- Reviews every learning unit individually
- Validates required fields
- Checks K-Level validity (K1–K6)
- Validates learning outcome quality
- Validates estimated duration
- Detects missing source locators
- Checks whether the title begins with an action word
- Carries forward validation flags from previous modules
- Calculates quality scores
- Generates overall review statistics and recommendations

---

## Project Structure

```
.
├── main.py
├── requirements.txt
├── learning_units_sample_1.json
├── review_report_generator.json
├── test_unit_report_generator.py
└── README.md
```

---

## Installation

Clone the repository and install the required packages.

```bash
pip install -r requirements.txt
```

---

## Running the API

Start the FastAPI server using:

```bash
uvicorn main:app --reload
```

The API will run at:

```
http://127.0.0.1:8000
```

Interactive API documentation is available at:

```
http://127.0.0.1:8000/docs
```

---

## API Endpoint

### POST `/generate-learning-unit-review-report`

Accepts a JSON object containing a book title and a list of learning units.

Returns:

- Review summary
- Individual learning unit reviews
- Overall recommendations

---

## Input Format

Example request:

```json
{
  "book_title": "Introduction to AI",
  "learning_units": [
    {
      "unit_id": "unit-001",
      "source_chapter_number": 1,
      "source_section_number": "1.1",
      "title": "Explain AI in daily life",
      "concept": "AI in daily life",
      "level": "K2",
      "outcome": "Explain the role of AI in daily life using common examples.",
      "estimated_minutes": 15,
      "source_locator": "pages 2-4",
      "validation_flags": []
    }
  ]
}
```

A complete sample input is included in:

```
learning_units_sample_1.json
```

---

## Output Format

The API returns:

- Review summary
- Ready, warning, and error counts
- Average estimated duration
- Individual unit reviews
- Quality scores
- Recommendations
- Overall recommendations

Example:

```json
{
  "review_summary": {
    "total_learning_units": 2,
    "ready_units": 1,
    "warning_units": 1,
    "error_units": 0
  }
}
```

A complete sample output is included in:

```
review_report_generator.json
```

---

## Validation Rules

Each learning unit is checked for:

- Missing title
- Missing concept
- Invalid K-Level
- Learning outcome shorter than 20 characters
- Missing estimated duration
- Estimated duration less than 5 minutes
- Estimated duration greater than 25 minutes
- Estimated duration outside the ideal range of 10–20 minutes
- Missing source locator
- Title that does not begin with a valid action word
- Existing validation flags from previous modules

---

## Quality Score

Each learning unit starts with a quality score of **100**.

---

## Running Tests

Run all unit tests with:

```bash
pytest
```

The test suite covers:

- Valid learning unit
- Missing source locator
- Invalid K-Level
- Weak learning outcome
- Invalid duration
- Existing validation flags
- Summary calculations
- Average estimated duration

---

## Tech Stack Used

- Python
- FastAPI
- Uvicorn
- Pytest
- HTTPX

---

