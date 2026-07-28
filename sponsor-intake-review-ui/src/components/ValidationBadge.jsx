function ValidationBadge({ status }) {
  const normalizedStatus = status || "unknown"

  return (
    <span className={`badge badge-${normalizedStatus}`}>
      {normalizedStatus}
    </span>
  )
}

export default ValidationBadge