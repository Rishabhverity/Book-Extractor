import { FileJson, Play, Upload } from 'lucide-react'

export default function FileUpload({
  onFile,
  onLoadSample,
  onRunDetection,
  canRunDetection,
  filename,
  error
}) {
  const handleChange = (event) => {
    const file = event.target.files?.[0]

    if (file) {
      onFile(file)
    }

    // Allows the same file to be selected again
    event.target.value = ''
  }

  return (
    <section className="upload-card">
      <div>
        <div className="eyebrow">
          <FileJson size={16} />
          JSON input
        </div>

        <h2>Upload a mapping file</h2>

        <p>
          Choose a JSON file first, then run detection when you are
          ready.
        </p>
      </div>

      <div className="upload-actions">
        <label className="button primary-button">
          <Upload size={17} />
          Choose JSON

          <input
            type="file"
            accept="application/json,.json"
            onChange={handleChange}
            hidden
          />
        </label>

        <button
          type="button"
          className="button secondary-button"
          onClick={onLoadSample}
        >
          Load sample data
        </button>

        <button
          type="button"
          className="button detect-button"
          onClick={onRunDetection}
          disabled={!canRunDetection}
        >
          <Play size={17} />
          Run detection
        </button>
      </div>

      {filename && (
        <p className="file-name">
          Selected: <strong>{filename}</strong>. Click Run detection
          to analyse it.
        </p>
      )}

      {error && (
        <div className="error-message" role="alert">
          {error}
        </div>
      )}
    </section>
  )
}