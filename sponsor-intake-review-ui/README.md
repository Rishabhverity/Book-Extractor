# Sponsor Intake Review UI

A standalone React application for uploading, pasting, validating, and reviewing sponsor intake JSON before the data is submitted to a backend API or stored in a database.

The application checks whether sponsor details and business outcomes contain the required information needed for the next stage of the:

---

## Features

### Upload JSON

Users can upload a sponsor intake JSON file from their device.

The application reads the selected file, parses the JSON, and displays a clear error when the file does not contain valid JSON.

### Paste JSON

Users can paste sponsor intake JSON directly into the input area and load it into the application.

### Sponsor Validation

The application validates the following sponsor fields:

* Sponsor name
* Organisation
* Department
* Contact name
* Contact email

It also checks whether the contact email has a valid email format.

### Business Outcome Validation

Each business outcome is checked for:

* Title
* Description
* Success metric
* Priority
* Target audience
* Duplicate titles
* Invalid outcome objects

### Validation Statuses

Each business outcome receives one of the following statuses:

| Status    | Meaning                                                              |
| --------- | -------------------------------------------------------------------- |
| `ready`   | All required fields are present                                      |
| `warning` | The outcome can be reviewed, but some recommended fields are missing |
| `error`   | Important required information is missing or invalid                 |

### Summary Cards

The application displays summary cards showing:

* Whether sponsor information is present
* Total business outcomes
* Ready outcomes
* Warning outcomes
* Error outcomes
* Duplicate outcomes

### Sponsor Details Panel

The sponsor details section displays:

* Sponsor name
* Organisation
* Department
* Contact name
* Contact email
* Sponsor validation status
* Sponsor validation flags

### Business Outcomes Table

The business outcomes table displays each outcome along with:

* Title
* Description
* Success metric
* Priority
* Target audience
* Validation status
* Validation flags

### Export Review Results

The completed review can be exported in two formats:

* JSON
* CSV

The JSON export contains both the original sponsor intake data and the generated review report.

The CSV export contains the business outcomes, their statuses, and their validation flags.

---

## Tech Stack

* React
* JavaScript
* Vite
* CSS
* ESLint
* Browser File API
* Blob API for file exports

---

## Project Structure

```text
sponsor-intake-review-ui/
│
├── public/
│
├── src/
│   ├── components/
│   │   ├── JsonInputPanel.jsx
│   │   ├── SummaryCards.jsx
│   │   ├── SponsorDetailsPanel.jsx
│   │   ├── BusinessOutcomeTable.jsx
│   │   └── ExportButtons.jsx
│   │
│   ├── sample-data/
│   │   └── sponsor_intake.json
│   │
│   ├── utils/
│   │   ├── ValidateSponsorIntake.js
│   │   └── exportReview.js
│   │
│   ├── App.jsx
│   ├── App.css
│   ├── index.css
│   └── main.jsx
│
├── eslint.config.js
├── index.html
├── package.json
├── package-lock.json
├── vite.config.js
└── README.md
```

---

## Installation

### 2. Open the project directory

```bash
cd sponsor-intake-review-ui
```

### 3. Install the dependencies

```bash
npm install
```

### 4. Start the development server

```bash
npm run dev
```

Vite will display a local development URL, usually:

```text
http://localhost:5173
```

Open the URL in your browser.

---

## Available Commands

### Start the development server

```bash
npm run dev
```

### Create a production build

```bash
npm run build
```

### Run ESLint

```bash
npm run lint
```

### Preview the production build

```bash
npm run preview
```

---

## Sample Input

```json
{
  "sponsor": {
    "name": "ABC Bank",
    "organization": "ABC Group",
    "department": "Digital Transformation",
    "contact_name": "Rahul Sharma",
    "contact_email": "rahul@abcbank.com"
  },
  "business_outcomes": [
    {
      "title": "Reduce customer support handling time",
      "description": "Use AI agents to reduce average customer support resolution time.",
      "success_metric": "Reduce average handling time by 20%",
      "priority": "high",
      "target_audience": "Customer support team"
    }
  ]
}
```

---

## Expected Review Result

A valid sponsor intake will produce a review similar to:

```json
{
  "sponsorReview": {
    "status": "ready",
    "flags": []
  },
  "outcomeReviews": [
    {
      "index": 0,
      "title": "Reduce customer support handling time",
      "status": "ready",
      "flags": []
    }
  ],
  "summary": {
    "sponsorPresent": true,
    "totalOutcomes": 1,
    "readyOutcomes": 1,
    "warningOutcomes": 0,
    "errorOutcomes": 0,
    "duplicateOutcomes": 0
  }
}
```

---

## Validation Rules

### Sponsor Rules

The sponsor must be an object containing the following fields:

| Field           | Requirement                                 |
| --------------- | ------------------------------------------- |
| `name`          | Required                                    |
| `organization`  | Required                                    |
| `department`    | Required                                    |
| `contact_name`  | Required                                    |
| `contact_email` | Required and must have a valid email format |

### Sponsor Flags

Possible sponsor flags include:

```text
missing_sponsor
missing_sponsor_name
missing_organization
missing_department
missing_contact_name
missing_contact_email
invalid_contact_email
```

If any sponsor flag is found, the sponsor status is set to:

```text
error
```

Otherwise, the sponsor status is:

```text
ready
```

---

## Business Outcome Rules

Each business outcome should contain:

| Field             | Requirement |
| ----------------- | ----------- |
| `title`           | Required    |
| `description`     | Required    |
| `success_metric`  | Required    |
| `priority`        | Required    |
| `target_audience` | Required    |

### Business Outcome Flags

Possible outcome flags include:

```text
invalid_outcome
missing_title
missing_description
missing_success_metric
missing_priority
missing_target_audience
duplicate_title
```

### Error Flags

The following flags produce an `error` status:

```text
missing_title
missing_description
duplicate_title
invalid_outcome
```

### Warning Flags

Missing recommended information such as a success metric, priority, or target audience produces a `warning` status when no error-level flags are present.

For example:

```text
missing_success_metric
missing_priority
missing_target_audience
```

---

## Duplicate Detection

Business outcome titles are normalised before comparison.

The validation process:

1. Removes leading and trailing spaces.
2. Converts the title to lowercase.
3. Replaces repeated spaces with a single space.
4. Counts how many times the normalised title appears.

For example, the following titles are treated as duplicates:

```text
Reduce Customer Support Time
reduce customer support time
  Reduce   Customer Support Time
```

Duplicate outcomes receive the following flag:

```text
duplicate_title
```

and their status is set to:

```text
error
```

---

## Example Invalid Input

```json
{
  "sponsor": {
    "name": "ABC Bank",
    "organization": "",
    "department": "Digital Transformation",
    "contact_name": "Rahul",
    "contact_email": "invalid-email"
  },
  "business_outcomes": [
    {
      "title": "Improve customer satisfaction",
      "description": "",
      "success_metric": "",
      "priority": "medium",
      "target_audience": ""
    }
  ]
}
```

Possible validation flags:

```text
missing_organization
invalid_contact_email
missing_description
missing_success_metric
missing_target_audience
```

---

## JSON Export Format

The exported JSON file is named:

```text
sponsor-intake-review.json
```

It contains:

```json
{
  "sponsor_intake": {
    "sponsor": {},
    "business_outcomes": []
  },
  "review_report": {
    "sponsorReview": {},
    "outcomeReviews": [],
    "summary": {}
  }
}
```

---

## CSV Export Format

The exported CSV file is named:

```text
sponsor-intake-review.csv
```

It contains the following columns:

```text
Title
Description
Success Metric
Priority
Target Audience
Status
Flags
```

When an outcome has multiple flags, they are separated using:

```text
|
```

Example:

```text
missing_success_metric | missing_target_audience
```

---

## Testing Edge Cases

The following cases can be used to test the application.

### Missing Sponsor

```json
{
  "business_outcomes": []
}
```

### Invalid Email

```json
{
  "sponsor": {
    "name": "ABC Bank",
    "organization": "ABC Group",
    "department": "Technology",
    "contact_name": "Rahul",
    "contact_email": "rahul-at-abcbank"
  },
  "business_outcomes": []
}
```

### Missing Business Outcome Fields

```json
{
  "sponsor": {
    "name": "ABC Bank",
    "organization": "ABC Group",
    "department": "Technology",
    "contact_name": "Rahul",
    "contact_email": "rahul@abcbank.com"
  },
  "business_outcomes": [
    {
      "title": "",
      "description": "",
      "success_metric": "",
      "priority": "",
      "target_audience": ""
    }
  ]
}
```

### Duplicate Titles

```json
{
  "sponsor": {
    "name": "ABC Bank",
    "organization": "ABC Group",
    "department": "Technology",
    "contact_name": "Rahul",
    "contact_email": "rahul@abcbank.com"
  },
  "business_outcomes": [
    {
      "title": "Reduce support time",
      "description": "Reduce customer support handling time.",
      "success_metric": "Reduce handling time by 20%",
      "priority": "high",
      "target_audience": "Support team"
    },
    {
      "title": "reduce support time",
      "description": "Improve support team efficiency.",
      "success_metric": "Reduce delays by 10%",
      "priority": "medium",
      "target_audience": "Support managers"
    }
  ]
}
```

### Invalid Outcome Object

```json
{
  "sponsor": {
    "name": "ABC Bank",
    "organization": "ABC Group",
    "department": "Technology",
    "contact_name": "Rahul",
    "contact_email": "rahul@abcbank.com"
  },
  "business_outcomes": [
    null,
    "invalid outcome"
  ]
}
```

### No Business Outcomes

```json
{
  "sponsor": {
    "name": "ABC Bank",
    "organization": "ABC Group",
    "department": "Technology",
    "contact_name": "Rahul",
    "contact_email": "rahul@abcbank.com"
  },
  "business_outcomes": []
}
```
