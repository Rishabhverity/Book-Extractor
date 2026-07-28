import { ChevronRight } from 'lucide-react'
import StatusBadge from './StatusBadge'

export default function TraceabilityTable({ rows, selectedId, onSelect }) {
  if (!rows.length) {
    return <div className="empty-state">No Business Outcomes match the selected filter.</div>
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Business Outcome</th>
            <th>Linked LO Count</th>
            <th>Linked TRUC Count</th>
            <th>Coverage Status</th>
            <th>Gaps</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr
              key={row.bo_id}
              className={selectedId === row.bo_id ? 'selected-row' : ''}
              onClick={() => onSelect(row)}
            >
              <td>
                <strong>{row.title}</strong>
                <span className="table-subtext">{row.bo_id}</span>
                <div className="row-flags">
                  {row.invalidMappings.length > 0 && <StatusBadge type="invalid-mapping">Invalid Mapping</StatusBadge>}
                  {row.duplicateMappings.length > 0 && <StatusBadge type="duplicate-mapping">Duplicate Mapping</StatusBadge>}
                </div>
              </td>
              <td>{row.linkedLoCount}</td>
              <td>{row.linkedTrucCount}</td>
              <td><StatusBadge>{row.coverageStatus}</StatusBadge></td>
              <td>{row.gaps.length ? row.gaps.join(', ') : 'No gaps'}</td>
              <td>
                <button className="icon-button" aria-label={`View ${row.title}`}>
                  <ChevronRight size={18} />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
