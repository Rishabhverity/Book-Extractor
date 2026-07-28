function SummaryCards({ summary }) {
  return (
    <section>
      <h2>Validation Summary</h2>

      <div className="summary-cards">
        <div className="summary-card">
          <h3>Sponsor Present</h3>
          <p>{summary?.sponsorPresent ? "Yes" : "No"}</p>
        </div>

        <div className="summary-card">
          <h3>Total Outcomes</h3>
          <p>{summary?.totalOutcomes ?? 0}</p>
        </div>

        <div className="summary-card">
          <h3>Ready Outcomes</h3>
          <p>{summary?.readyOutcomes ?? 0}</p>
        </div>

        <div className="summary-card">
          <h3>Warning Outcomes</h3>
          <p>{summary?.warningOutcomes ?? 0}</p>
        </div>

        <div className="summary-card">
          <h3>Error Outcomes</h3>
          <p>{summary?.errorOutcomes ?? 0}</p>
        </div>

        <div className="summary-card">
          <h3>Duplicate Outcomes</h3>
          <p>{summary?.duplicateOutcomes ?? 0}</p>
        </div>
      </div>
    </section>
  )
}

export default SummaryCards