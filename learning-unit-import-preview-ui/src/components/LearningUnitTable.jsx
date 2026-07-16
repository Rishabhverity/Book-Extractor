function LearningUnitTable({ learningUnits,onRowClick, }) {
  return (
    <section>
      <h2>Learning Units</h2>

      <table>
        <thead>
          <tr>
            <th>Unit ID</th>
            <th>Title</th>
            <th>Concept</th>
            <th>Level</th>
            <th>Duration</th>
            <th>Source Locator</th>
            <th>Status</th>
            <th>Severity</th>
            <th>Quality Scote</th>
            <th>Flags</th>
          </tr>
        </thead>

        <tbody>
          {learningUnits.map((unit, index) => (
            <tr key={unit.unit_id || index}
            onClick={()=>onRowClick(unit)}>
              <td>{unit.unit_id || "Missing ID"}</td>
              <td>{unit.title || "Missing title"}</td>
              <td>{unit.concept || "-"}</td>
              <td>{unit.level || "-"}</td>
              <td>{unit.estimated_minutes ?? "-"} min</td>
              <td>
                {unit.source_locator ? (
                    unit.source_locator
                ) : (
                    <span className="badge severity-warning">
                    Missing source
                    </span>
                )}
                </td>
              <td>
                <span className={`badge status-${unit.status}`}>
                    {unit.status}
                </span>
                </td>

                <td>
                <span className={`badge severity-${unit.severity}`}>
                    {unit.severity}
                </span>
                =</td>
              <td>
                {unit.quality_score !== null ? (
                    <>
                    {unit.quality_score}

                    {unit.quality_score < 70 && (
                        <span className="badge severity-warning">
                        Needs review
                        </span>
                    )}
                    </>
                ) : (
                    "Not reviewed"
                )}
                </td>
              <td>{unit.flags.length>0
                ? unit.flags.join(" , ")
                : "None"}</td>
             
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}

export default LearningUnitTable