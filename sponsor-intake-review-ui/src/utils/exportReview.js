function downloadFile(content, fileName, mimeType) {
  const blob = new Blob([content], { type: mimeType })
  const url = URL.createObjectURL(blob)

  const link = document.createElement("a")
  link.href = url
  link.download = fileName

  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

  URL.revokeObjectURL(url)
}

export function exportReviewAsJson(sponsorData, reviewResult) {
  const exportData = {
    sponsor_intake: sponsorData,
    review_report: reviewResult
  }

  const jsonContent = JSON.stringify(exportData, null, 2)

  downloadFile(
    jsonContent,
    "sponsor-intake-review.json",
    "application/json"
  )
}

function escapeCsvValue(value) {
  const text = String(value ?? "")

  return `"${text.replace(/"/g, '""')}"`
}

export function exportReviewAsCsv(sponsorData, reviewResult) {
  const outcomes = Array.isArray(sponsorData?.business_outcomes)
    ? sponsorData.business_outcomes
    : []

  const headers = [
    "Title",
    "Description",
    "Success Metric",
    "Priority",
    "Target Audience",
    "Status",
    "Flags"
  ]

  const rows = outcomes.map((outcome, index) => {
    const review = reviewResult.outcomeReviews[index]

    return [
      outcome?.title,
      outcome?.description,
      outcome?.success_metric,
      outcome?.priority,
      outcome?.target_audience,
      review?.status,
      review?.flags?.join(" | ")
    ]
  })

  const csvContent = [
    headers.map(escapeCsvValue).join(","),
    ...rows.map((row) =>
      row.map(escapeCsvValue).join(",")
    )
  ].join("\n")

  downloadFile(
    csvContent,
    "sponsor-intake-review.csv",
    "text/csv;charset=utf-8"
  )
}