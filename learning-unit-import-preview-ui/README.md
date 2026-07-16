# Learning Unit Import Preview UI

A standalone React application for previewing exported learning unit data before it is imported into a larger learning management system.

The application allows users to upload exported **JSON**, **CSV**, or **Excel** learning unit files, review the data, filter and search learning units, inspect individual units, and export the filtered results as CSV.

---

## Features

### File Upload

- Upload Learning Unit files in:
  - JSON
  - CSV
  - Excel (.xlsx/.xls)
- Displays an error if the uploaded file format is invalid.
- Validates uploaded data before displaying it.

---

### Summary Dashboard

Displays a quick overview of the uploaded learning units:

- Total Learning Units
- Ready Units
- Warning Units
- Error Units
- Average Estimated Minutes

---

### Learning Unit Table

Displays each learning unit with important information including:

- Unit ID
- Title
- Concept
- Level
- Estimated Duration
- Source Locator
- Status
- Severity
- Quality Score
- Validation Flags

Rows are clickable to display additional information.

---

### Search & Filters

Supports filtering learning units by:

- Show All
- Ready Only
- Warning Only
- Error Only
- Missing Source Locator
- Weak Outcome

Also supports searching by:

- Title
- Concept

---

### Unit Detail Panel

Selecting a learning unit displays:

- Full Learning Outcome
- Source Chapter Number
- Source Section Number
- Recommendations
- Validation Flags

---

### CSV Export

Export the currently filtered learning units as a CSV file.

---

### Validation

The application validates uploaded data and displays appropriate warnings or errors.

Validation includes:

- Missing `learning_units`
- Empty `learning_units`
- Missing `review_report`
- Missing source locator
- Missing title
- Missing unit ID
- Quality score below 70
- Error severity highlighting

---

## Tech Stack

- React
- Vite
- JavaScript 
- PapaParse (CSV parsing)
- SheetJS (XLSX parsing)

---

## Project Structure

```text
learning-unit-import-preview-ui/
│
├── sample-data/
│   └── learning_units_sample.json
│
├── src/
│   ├── components/
│   │   ├── FileUpload.jsx
│   │   ├── Filters.jsx
│   │   ├── LearningUnitTable.jsx
│   │   ├── SummaryCards.jsx
│   │   └── UnitDetailPanel.jsx
│   │
│   ├── utils/
│   │   ├── exportCsv.js
│   │   └── parseFile.js
│   │
│   ├── App.jsx
│   ├── App.css
│   ├── index.css
│   └── main.jsx
│
├── package.json
└── README.md
```

---

## Installation

```bash
cd learning-unit-import-preview-ui
```

Install dependencies:

```bash
npm install
```

---

## Running the Project

Start the development server:

```bash
npm run dev
```

Open the URL displayed by Vite (typically):

```
http://localhost:5173
```

---

## Supported File Formats

- JSON
- CSV
- XLS
- XLSX

---

## Sample Input

A sample learning unit file is included in:

```text
sample-data/
```

This sample demonstrates:

- Ready units
- Warning units
- Error units
- Missing source locator
- Weak outcome
- Missing title
- Missing Unit ID
- Recommendations
- Validation flags

---

## Validation Behaviour

The application performs the following checks:

| Validation | Behaviour |
|------------|-----------|
| Missing `learning_units` | Displays an error |
| Empty `learning_units` | Displays an error |
| Missing `review_report` | Displays a warning but still loads learning units |
| Missing source locator | Warning badge |
| Missing title | Warning shown in table |
| Missing unit ID | Warning shown in table |
| Quality score < 70 | Displays "Needs Review" |
| Error severity | Highlighted as Not Ready |

---

## Search & Filtering

Users can:

- Search by title
- Search by concept
- Filter ready units
- Filter warning units
- Filter error units
- Filter units with missing source locators
- Filter units with weak outcomes

Filters update the table immediately.

---

## CSV Export

The application supports exporting the currently filtered learning units as a CSV file using the **Export CSV** button.

Only the rows currently visible after filtering are exported.
