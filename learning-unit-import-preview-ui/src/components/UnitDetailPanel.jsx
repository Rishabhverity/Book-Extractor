function UnitDetailPanel({ selectedUnit, onClose }) {
  if (!selectedUnit) {
    return null
  }

  return (
    <section>
      <div>
        <h2>Unit Details</h2>

        <button type="button" onClick={onClose}>
          Close
        </button>
      </div>

      <p>
        <strong>Unit ID:</strong>{" "}
        {selectedUnit.unit_id || "Missing ID"}
      </p>

      <p>
        <strong>Title:</strong>{" "}
        {selectedUnit.title || "Missing title"}
      </p>

      <p>
        <strong>Outcome:</strong>{" "}
        {selectedUnit.outcome || "No outcome provided"}
      </p>

      <p>
        <strong>Source chapter:</strong>{" "}
        {selectedUnit.source_chapter_number ?? "Not provided"}
      </p>

      <p>
        <strong>Source section:</strong>{" "}
        {selectedUnit.source_section_number ?? "Not provided"}
      </p>

      <div>
        <strong>Recommendations:</strong>

        {selectedUnit.recommendations?.length > 0 ? (
          <ul>
            {selectedUnit.recommendations.map(
              (recommendation, index) => (
                <li key={index}>{recommendation}</li>
              )
            )}
          </ul>
        ) : (
          <p>No recommendations</p>
        )}
      </div>

      <div>
        <strong>Validation flags:</strong>

        {selectedUnit.flags?.length > 0 ? (
          <ul>
            {selectedUnit.flags.map((flag, index) => (
              <li key={index}>{flag}</li>
            ))}
          </ul>
        ) : (
          <p>No flags</p>
        )}
      </div>
    </section>
  )
}

export default UnitDetailPanel