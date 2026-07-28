import {
  exportReviewAsCsv,
  exportReviewAsJson
} from "../utils/exportReview"

function ExportButtons({ sponsorData, reviewResult }) {
  return (
    <section>
      <h2>Export Review</h2>

      <div className="export-buttons">
        <button
          type="button"
          onClick={() =>
            exportReviewAsJson(sponsorData, reviewResult)
          }
        >
          Export JSON
        </button>

        <button
          type="button"
          onClick={() =>
            exportReviewAsCsv(sponsorData, reviewResult)
          }
        >
          Export CSV
        </button>
      </div>
    </section>
  )
}

export default ExportButtons