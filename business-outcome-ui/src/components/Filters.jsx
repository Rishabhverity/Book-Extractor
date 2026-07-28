const filters = [
  ['all', 'All'],
  ['covered', 'Covered'],
  ['partially-covered', 'Partially Covered'],
  ['uncovered', 'Uncovered'],
  ['invalid', 'Invalid mappings'],
  ['duplicate', 'Duplicate mappings'],
  ['lo-without-truc', 'LOs without TRUCs']
]

export default function Filters({ value, onChange, counts }) {
  return (
    <div className="filters" aria-label="Traceability filters">
      {filters.map(([key, label]) => (
        <button
          key={key}
          className={`filter-button ${value === key ? 'active' : ''}`}
          onClick={() => onChange(key)}
        >
          {label}
          <span>{counts[key] ?? 0}</span>
        </button>
      ))}
    </div>
  )
}
