import { useState } from "react"

function JsonInputPanel({ onDataLoaded }) {
  const [jsonText, setJsonText] = useState("")
  const [errorMessage, setErrorMessage] = useState("")

  function handleFileUpload(event) {
    const selectedFile = event.target.files[0]

    if (!selectedFile) {
      return
    }

    if (!selectedFile.name.endsWith(".json")) {
      setErrorMessage("Please select a JSON file.")
      return
    }

    const reader = new FileReader()

    reader.onload = function () {
      try {
        const parsedData = JSON.parse(reader.result)

        onDataLoaded(parsedData)
        setJsonText(JSON.stringify(parsedData, null, 2))
        setErrorMessage("")
      } catch {
        setErrorMessage("The selected file contains invalid JSON.")
      }
    }

    reader.onerror = function () {
      setErrorMessage("The file could not be read.")
    }

    reader.readAsText(selectedFile)
  }

  function handlePasteSubmit() {
    if (jsonText.trim() === "") {
      setErrorMessage("Paste some JSON before submitting.")
      return
    }

    try {
      const parsedData = JSON.parse(jsonText)

      onDataLoaded(parsedData)
      setErrorMessage("")
    } catch {
      setErrorMessage("The pasted text is not valid JSON.")
    }
  }

  return (
    <section>
      <h2>Load Sponsor Intake</h2>

      <div>
        <label htmlFor="json-file">Upload JSON file</label>

        <input
          id="json-file"
          type="file"
          accept=".json,application/json"
          onChange={handleFileUpload}
        />
      </div>

      <p>Or paste JSON below:</p>

      <textarea
        rows="12"
        value={jsonText}
        onChange={(event) => setJsonText(event.target.value)}
        placeholder="Paste sponsor intake JSON here"
      />

      <div>
        <button type="button" onClick={handlePasteSubmit}>
          Review JSON
        </button>
      </div>

      {errorMessage && (
        <p className="error-message">{errorMessage}</p>
      )}
    </section>
  )
}

export default JsonInputPanel