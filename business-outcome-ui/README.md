# BO–LO–TRUC Traceability Review UI

A standalone React frontend for reviewing whether each **Business Outcome (BO)** is correctly mapped through a **Learning Objective (LO)** to a **TRUC**.

The tool is intended for testing and sign-off review. It helps reviewers identify missing links, incomplete coverage, invalid IDs, and repeated mappings before data is integrated into a larger system.

## Features

- Upload a BO–LO–TRUC mapping JSON file.
- Clear validation errors for invalid JSON or missing required arrays.
- Summary cards for:
  - Total Business Outcomes
  - Covered BOs
  - Partially Covered BOs
  - Uncovered BOs
  - LOs without TRUCs
  - Invalid mappings
- Traceability table showing:
  - Business Outcome
  - Linked LO count
  - Linked TRUC count
  - Coverage status
  - Gaps
  - Review action
- Status badges for covered, partially covered, uncovered, invalid, and duplicate mappings.
- Detail panel for each Business Outcome.
- Filters for coverage issues and mapping problems.
- Search by BO or LO ID/title.
- Export the currently filtered table as CSV.
- Built-in sample data for immediate testing.
- No backend, database, authentication, or production integration.

## Mapping Rules

| Condition | Result |
|---|---|
| BO has at least one valid LO and every linked LO has a valid TRUC | Covered |
| BO has a valid LO but one or more linked LOs have no TRUC | Partially Covered |
| BO has no valid LO | Uncovered |
| A mapping references an unknown BO, LO, or TRUC ID | Invalid Mapping |
| The same BO–LO–TRUC combination appears more than once | Duplicate Mapping |

Invalid or duplicate mappings are reported separately. Duplicate rows are ignored when calculating unique LO and TRUC counts.

## Tech Stack

- React
- Vite
- JavaScript
- CSS
- Lucide React icons

## Project Structure

```text
bo-lo-truc-review-ui/
├── public/
│   └── sample-bo-lo-truc-mapping.json
├── src/
│   ├── components/
│   │   ├── DetailPanel.jsx
│   │   ├── FileUpload.jsx
│   │   ├── Filters.jsx
│   │   ├── StatusBadge.jsx
│   │   ├── SummaryCards.jsx
│   │   └── TraceabilityTable.jsx
│   ├── utils/
│   │   ├── analyseMappings.js
│   │   └── exportCsv.js
│   ├── App.jsx
│   ├── main.jsx
│   ├── sampleData.js
│   └── styles.css
├── .gitignore
├── index.html
├── package.json
└── README.md
```

## Setup

### 1. Open the project folder

```bash
cd bo-lo-truc-review-ui
```

### 2. Install dependencies

```bash
npm install
```

### 3. Start the development server

```bash
npm run dev
```

Open the local URL shown by Vite, usually:

```text
http://localhost:5173
```

## Production Build

```bash
npm run build
```

Preview the production build locally:

```bash
npm run preview
```

## Expected JSON Input

The root JSON object must contain these four arrays:

- `business_outcomes`
- `learning_objectives`
- `trucs`
- `mappings`

Example:

```json
{
  "project_name": "AI Customer Support Training",
  "business_outcomes": [
    {
      "bo_id": "BO-001",
      "title": "Reduce customer support handling time",
      "description": "Reduce average handling time by 20%."
    }
  ],
  "learning_objectives": [
    {
      "lo_id": "LO-001",
      "title": "Apply an AI-assisted response workflow"
    }
  ],
  "trucs": [
    {
      "truc_id": "TRUC-001",
      "title": "Guided Customer Query Simulation"
    }
  ],
  "mappings": [
    {
      "bo_id": "BO-001",
      "lo_id": "LO-001",
      "truc_id": "TRUC-001"
    }
  ]
}
```

A mapping may omit `truc_id` to represent a BO linked to an LO that does not yet have a TRUC:

```json
{
  "bo_id": "BO-002",
  "lo_id": "LO-002"
}
```

## Example Review Result

For the built-in sample file, the UI identifies:

```json
{
  "total_business_outcomes": 4,
  "covered_bos": 2,
  "partially_covered_bos": 1,
  "uncovered_bos": 1,
  "los_without_trucs": 1,
  "invalid_mappings": 2,
  "duplicate_mapping_rows": 2
}
```

The UI does not generate a separate JSON output file. It displays the calculated review report in the browser and allows the filtered table to be exported as CSV.

## CSV Export Columns

The exported CSV contains:

```text
Business Outcome ID
Business Outcome
Linked LO Count
Linked TRUC Count
Coverage Status
Gaps
Invalid Mapping Count
Duplicate Mapping Count
```

Only rows matching the active filter and search query are exported.

## Testing the UI

1. Start the app with `npm run dev`.
2. Click **Load sample data** to view the built-in test cases.
3. Try each filter.
4. Click a Business Outcome row to open its detail panel.
5. Upload `public/sample-bo-lo-truc-mapping.json` to test file upload.
6. Remove a comma or bracket from the JSON and upload it to verify the invalid JSON error.
7. Add an unknown ID such as `LO-999` to verify invalid mapping detection.
8. Repeat a mapping row to verify duplicate mapping detection.
9. Click **Export filtered CSV** to download the currently visible rows.

## Notes

- All validation and analysis runs in the browser.
- Uploaded files are not sent to a server.
- This project intentionally has no backend or database.
- The UI can later be connected to an API, but no integration is included in this version.
