import ValidationBadge from "./ValidationBadge"
function BusinessOutcomeTable({ outcomes, outcomeReviews }) {
  return (
    <section>
      <h2>Business Outcomes</h2>

      <table>
        <thead>
          <tr>
            <th>Title</th>
            <th>Description</th>
            <th>Success Metric</th>
            <th>Priority</th>
            <th>Target Audience</th>
            <th>Status</th>
            <th>Flags</th>
          </tr>
        </thead>

        <tbody>
          {outcomes.map((outcome, index) => {
            const review = outcomeReviews[index]

            return (
              <tr key={index}>
                <td>{outcome.title || "Not provided"}</td>
                <td>{outcome.description || "Not provided"}</td>
                <td>{outcome.success_metric || "Not provided"}</td>
                <td>{outcome.priority || "Not provided"}</td>
                <td>{outcome.target_audience || "Not provided"}</td>
                <td>
                    <ValidationBadge status={review?.status} />
                    </td>
                <td>
                  {review?.flags?.length > 0
                    ? review.flags.join(", ")
                    : "None"}
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </section>
  )
}

export default BusinessOutcomeTable