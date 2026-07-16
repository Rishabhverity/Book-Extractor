export function exportCsv(rows) {
  if (rows.length === 0) {
    return
  }

  const columns = [
    "unit_id",
    "title",
    "concept",
    "level",
    "outcome",
    "estimated_minutes",
    "source_locator",
    "status",
    "severity",
    "quality_score",
    "flags",
  ]

  const header = columns.join(",")

  const csvRows = rows.map((row) => {
    return columns
      .map((column) => {
        let value = row[column]

        if (Array.isArray(value)) {
          value = value.join(" | ")
        }

        const safeValue = String(value ?? "").replaceAll('"', '""')

        return `"${safeValue}"`
      })
      .join(",")
  })

  const csvContent = [header, ...csvRows].join("\n")

  const blob = new Blob([csvContent], {
    type: "text/csv;charset=utf-8;",
  })

  const url = URL.createObjectURL(blob)

  const link = document.createElement("a")
  link.href = url
  link.download = "filtered-learning-units.csv"
  link.click()

  URL.revokeObjectURL(url)
}