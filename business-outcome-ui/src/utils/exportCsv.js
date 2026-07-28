const escapeCsv = (value) => {
  const stringValue = String(value ?? '')
  return `"${stringValue.replaceAll('"', '""')}"`
}

export function exportRowsToCsv(rows, filename = 'traceability-review.csv') {
  const headers = [
    'Business Outcome ID',
    'Business Outcome',
    'Linked LO Count',
    'Linked TRUC Count',
    'Coverage Status',
    'Gaps',
    'Invalid Mapping Count',
    'Duplicate Mapping Count'
  ]

  const lines = [
    headers.map(escapeCsv).join(','),
    ...rows.map((row) => [
      row.bo_id,
      row.title,
      row.linkedLoCount,
      row.linkedTrucCount,
      row.coverageStatus,
      row.gaps.join('; ') || 'None',
      row.invalidMappings.length,
      row.duplicateMappings.length
    ].map(escapeCsv).join(','))
  ]

  const blob = new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  anchor.click()
  URL.revokeObjectURL(url)
}
