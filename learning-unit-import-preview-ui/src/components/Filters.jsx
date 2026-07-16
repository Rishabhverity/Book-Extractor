function Filters({
  searchText,
  onSearchChange,
  statusFilter,
  onStatusChange,
}) {
  return (
    <section>
      <h2>Filters</h2>

      <div>
        <label htmlFor="search">Search by title or concept</label>

        <input
          id="search"
          type="text"
          placeholder="Search learning units..."
          value={searchText}
          onChange={(event) => onSearchChange(event.target.value)}
        />
      </div>

      <div>
        <label htmlFor="status-filter">Filter units</label>

        <select
          id="status-filter"
          value={statusFilter}
          onChange={(event) => onStatusChange(event.target.value)}
        >
          <option value="all">Show all</option>
          <option value="ready">Ready only</option>
          <option value="warning">Warnings only</option>
          <option value="error">Errors only</option>
          <option value="missing-source">Missing source locator</option>
          <option value="weak-outcome">Weak outcome</option>
        </select>
      </div>
    </section>
  )
}

export default Filters