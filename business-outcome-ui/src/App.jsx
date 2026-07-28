import { useMemo, useState } from 'react'
import { Download, GitBranch, Search } from 'lucide-react'
import DetailPanel from './components/DetailPanel'
import FileUpload from './components/FileUpload'
import Filters from './components/Filters'
import SummaryCards from './components/SummaryCards'
import TraceabilityTable from './components/TraceabilityTable'
import { sampleData } from './sampleData'
import { analyseMappings } from './utils/analyseMappings'
import { exportRowsToCsv } from './utils/exportCsv'

const filterRows = (rows, filter) => {
  switch (filter) {
    case 'covered':
      return rows.filter((row) => row.coverageStatus === 'Covered')

    case 'partially-covered':
      return rows.filter(
        (row) => row.coverageStatus === 'Partially Covered'
      )

    case 'uncovered':
      return rows.filter((row) => row.coverageStatus === 'Uncovered')

    case 'invalid':
      return rows.filter((row) => row.invalidMappings.length > 0)

    case 'duplicate':
      return rows.filter((row) => row.duplicateMappings.length > 0)

    case 'lo-without-truc':
      return rows.filter((row) => row.losWithoutTrucs.length > 0)

    default:
      return rows
  }
}

function App() {
  const [report, setReport] = useState(null)

  // Stores the uploaded JSON before detection runs
  const [pendingData, setPendingData] = useState(null)

  const [filename, setFilename] = useState('')
  const [error, setError] = useState('')
  const [filter, setFilter] = useState('all')
  const [query, setQuery] = useState('')
  const [selectedRow, setSelectedRow] = useState(null)

  // Selects JSON data without running detection
  const prepareData = (data, name) => {
    setPendingData(data)
    setFilename(name)
    setError('')

    // Remove any previous detection results
    setReport(null)

    setFilter('all')
    setQuery('')
    setSelectedRow(null)
  }

  const handleFile = async (file) => {
    try {
      if (!file.name.toLowerCase().endsWith('.json')) {
        throw new Error('Please upload a .json file.')
      }

      const text = await file.text()
      const parsed = JSON.parse(text)

      // Only store the JSON
      prepareData(parsed, file.name)
    } catch (uploadError) {
      setPendingData(null)
      setFilename('')
      setReport(null)

      setError(
        uploadError instanceof SyntaxError
          ? 'Invalid JSON syntax. Check commas, quotation marks, and brackets.'
          : uploadError.message
      )
    }
  }

  // Runs only after the button is clicked
  const handleRunDetection = () => {
    if (!pendingData) {
      setError('Choose a valid JSON file before running detection.')
      return
    }

    try {
      const nextReport = analyseMappings(pendingData)

      setReport(nextReport)
      setError('')
      setFilter('all')
      setQuery('')
      setSelectedRow(null)
    } catch (detectionError) {
      setReport(null)

      setError(
        detectionError.message ||
          'Detection failed. Check the JSON structure.'
      )
    }
  }

  const filteredRows = useMemo(() => {
    if (!report) {
      return []
    }

    const statusFiltered = filterRows(report.rows, filter)
    const term = query.trim().toLowerCase()

    if (!term) {
      return statusFiltered
    }

    return statusFiltered.filter((row) => {
      const boMatches =
        row.bo_id.toLowerCase().includes(term) ||
        row.title.toLowerCase().includes(term)

      const loMatches = row.loGroups.some((lo) => {
        return (
          lo.lo_id.toLowerCase().includes(term) ||
          lo.title.toLowerCase().includes(term)
        )
      })

      return boMatches || loMatches
    })
  }, [report, filter, query])

  const filterCounts = useMemo(() => {
    if (!report) {
      return {
        all: 0,
        covered: 0,
        'partially-covered': 0,
        uncovered: 0,
        invalid: 0,
        duplicate: 0,
        'lo-without-truc': 0
      }
    }

    return {
      all: report.rows.length,
      covered: filterRows(report.rows, 'covered').length,
      'partially-covered': filterRows(
        report.rows,
        'partially-covered'
      ).length,
      uncovered: filterRows(report.rows, 'uncovered').length,
      invalid: filterRows(report.rows, 'invalid').length,
      duplicate: filterRows(report.rows, 'duplicate').length,
      'lo-without-truc': filterRows(
        report.rows,
        'lo-without-truc'
      ).length
    }
  }, [report])

  return (
    <main className="app-shell">
      <header className="app-header">
        <div className="brand-mark">
          <GitBranch size={22} />
        </div>

        <div>
          <p className="eyebrow">Standalone review utility</p>
          <h1>BO–LO–TRUC Traceability Review</h1>

          <p>
            Find missing, invalid, duplicate, and incomplete mappings
            before sign-off.
          </p>
        </div>
      </header>

      <FileUpload
        onFile={handleFile}
        onLoadSample={() =>
          prepareData(
            sampleData,
            'sample-bo-lo-truc-mapping.json'
          )
        }
        onRunDetection={handleRunDetection}
        canRunDetection={Boolean(pendingData)}
        filename={filename}
        error={error}
      />

      {!report ? (
        <section className="waiting-card">
          <h2>No detection results yet</h2>

          <p>
            Choose a JSON file, then click{' '}
            <strong>Run detection</strong>.
          </p>
        </section>
      ) : (
        <>
          <section className="project-heading">
            <div>
              <p className="eyebrow">Current review</p>
              <h2>{report.projectName}</h2>
            </div>

            <button
              className="button secondary-button"
              onClick={() => exportRowsToCsv(filteredRows)}
              disabled={!filteredRows.length}
            >
              <Download size={17} />
              Export filtered CSV
            </button>
          </section>

          <SummaryCards summary={report.summary} />

          <section className="review-card">
            <div className="review-toolbar">
              <Filters
                value={filter}
                onChange={setFilter}
                counts={filterCounts}
              />

              <label className="search-box">
                <Search size={17} />

                <input
                  value={query}
                  onChange={(event) =>
                    setQuery(event.target.value)
                  }
                  placeholder="Search BO or LO"
                />
              </label>
            </div>

            <div className="review-layout">
              <div className="table-section">
                <TraceabilityTable
                  rows={filteredRows}
                  selectedId={selectedRow?.bo_id}
                  onSelect={setSelectedRow}
                />

                {report.orphanInvalidMappings.length > 0 && (
                  <div className="orphan-warning">
                    <strong>
                      {report.orphanInvalidMappings.length}{' '}
                      invalid mapping
                      {report.orphanInvalidMappings.length > 1
                        ? 's'
                        : ''}
                    </strong>{' '}
                    reference unknown Business Outcome IDs and
                    cannot appear as normal table rows.
                  </div>
                )}
              </div>

              <DetailPanel
                row={selectedRow}
                onClose={() => setSelectedRow(null)}
              />
            </div>
          </section>
        </>
      )}
    </main>
  )
}

export default App