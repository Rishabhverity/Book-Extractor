import { useState } from "react"
import FileUpload from "./components/FileUpload"
import SummaryCards from "./components/SummaryCard"
import LearningUnitTable from "./components/LearningUnitTable"
import UnitDetailPanel from "./components/UnitDetailPanel"
import Filters from "./components/Filters"
import { exportCsv } from "../utils/exportCsv"
import { parseFile } from "../utils/parseFiles"
import "./App.css"

function App() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [fileData, setFileData] = useState(null)
  const [errorMessage, setErrorMessage] = useState("")
  const [warningMessage, setWarningMessage] = useState("")
  const [selectedUnit, setSelectedUnit] = useState(null)
  const [searchText, setSearchText] = useState("")
  const [statusFilter, setStatusFilter] = useState("all")

  const unitReviews =
    fileData?.review_report?.unit_reviews || []

  const normalizedRows =
    fileData?.learning_units?.map((unit) => {
      const matchingReview = unitReviews.find(
        (review) => review.unit_id === unit.unit_id
      )

      return {
        ...unit,
        status: matchingReview?.status || "unknown",
        severity: matchingReview?.severity || "warning",
        quality_score:
          matchingReview?.quality_score ?? null,
        flags:
          matchingReview?.flags ||
          unit.validation_flags ||
          [],
        recommendations:
          matchingReview?.recommendations || [],
      }
    }) || []

  const filteredRows = normalizedRows.filter((unit) => {
    const searchValue = searchText.toLowerCase().trim()

    const title = String(unit.title || "").toLowerCase()
    const concept = String(
      unit.concept || ""
    ).toLowerCase()

    const matchesSearch =
      title.includes(searchValue) ||
      concept.includes(searchValue)

    let matchesFilter = true

    if (statusFilter === "ready") {
      matchesFilter = unit.status === "ready"
    }

    if (statusFilter === "warning") {
      matchesFilter =
        unit.status === "needs_review" ||
        unit.severity === "warning"
    }

    if (statusFilter === "error") {
      matchesFilter =
        unit.status === "error" ||
        unit.status === "not_ready" ||
        unit.severity === "error"
    }

    if (statusFilter === "missing-source") {
      matchesFilter = !unit.source_locator
    }

    if (statusFilter === "weak-outcome") {
      matchesFilter =
        unit.flags.includes("weak_outcome") ||
        !unit.outcome ||
        unit.outcome.trim().length < 20
    }

    return matchesSearch && matchesFilter
  })

  async function handleFileSelect(file) {
    setSelectedFile(file)
    setFileData(null)
    setSelectedUnit(null)
    setSearchText("")
    setStatusFilter("all")
    setErrorMessage("")
    setWarningMessage("")

    try {
      const parsedData = await parseFile(file)

      if (!Array.isArray(parsedData.learning_units)) {
        setErrorMessage(
          "This file does not contain learning_units."
        )
        return
      }

      if (parsedData.learning_units.length === 0) {
        setErrorMessage(
          "The learning_units array is empty."
        )
        return
      }

      if (!parsedData.review_report) {
        setWarningMessage("Review report not found.")
      }

      setFileData(parsedData)
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  return (
    <main className="app">
      <div className="app-container">
        <header className="app-header">
          <p className="app-label">Import preview</p>

          <h1>Learning Unit Preview</h1>

          <p className="app-description">
            Upload exported learning unit data and review it
            before importing.
          </p>
        </header>

        <section className="upload-card">
          <FileUpload onFileSelect={handleFileSelect} />

          {selectedFile && (
            <p className="selected-file">
              Selected file:
              <strong>{selectedFile.name}</strong>
            </p>
          )}
        </section>

        {errorMessage && (
          <div className="message error-message">
            {errorMessage}
          </div>
        )}

        {warningMessage && (
          <div className="message warning-message">
            {warningMessage}
          </div>
        )}

        {fileData && (
          <section className="content-section">
            <div className="content-header">
              <div>
                <p className="section-label">Book</p>

                <h2>
                  {fileData.book_title || "Untitled Book"}
                </h2>
              </div>

              <button
                className="export-button"
                type="button"
                onClick={() => exportCsv(filteredRows)}
                disabled={filteredRows.length === 0}
              >
                Export CSV
              </button>
            </div>

            <SummaryCards
              learningUnits={fileData.learning_units}
              reviewSummary={
                fileData.review_report?.review_summary
              }
            />

            <div className="filter-section">
              <Filters
                searchText={searchText}
                onSearchChange={setSearchText}
                statusFilter={statusFilter}
                onStatusChange={setStatusFilter}
              />
            </div>

            <div className="results-header">
              <h3>Learning Units</h3>

              <p>
                Showing {filteredRows.length} of{" "}
                {normalizedRows.length}
              </p>
            </div>

            <div className="table-container">
              {filteredRows.length > 0 ? (
                <LearningUnitTable
                  learningUnits={filteredRows}
                  onRowClick={setSelectedUnit}
                />
              ) : (
                <div className="empty-state">
                  <h3>No results found</h3>
                  <p>
                    Try changing your search or filter.
                  </p>
                </div>
              )}
            </div>

            <UnitDetailPanel
              selectedUnit={selectedUnit}
              onClose={() => setSelectedUnit(null)}
            />
          </section>
        )}
      </div>
    </main>
  )
}

export default App