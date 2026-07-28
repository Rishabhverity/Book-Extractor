import { AlertTriangle, CheckCircle2, Lightbulb, X } from 'lucide-react'
import StatusBadge from './StatusBadge'

export default function DetailPanel({ row, onClose }) {
  if (!row) {
    return (
      <aside className="detail-panel detail-placeholder">
        <div>
          <h3>Select a Business Outcome</h3>
          <p>Click a row to inspect its Learning Objectives, TRUC mappings, warnings, and recommendations.</p>
        </div>
      </aside>
    )
  }

  return (
    <aside className="detail-panel">
      <div className="detail-header">
        <div>
          <span className="eyebrow">{row.bo_id}</span>
          <h2>{row.title}</h2>
        </div>
        <button className="icon-button" onClick={onClose} aria-label="Close details"><X size={18} /></button>
      </div>

      <div className="detail-statuses">
        <StatusBadge>{row.coverageStatus}</StatusBadge>
        {row.invalidMappings.length > 0 && <StatusBadge type="invalid-mapping">Invalid Mapping</StatusBadge>}
        {row.duplicateMappings.length > 0 && <StatusBadge type="duplicate-mapping">Duplicate Mapping</StatusBadge>}
      </div>

      {row.description && <p className="detail-description">{row.description}</p>}

      <section className="detail-section">
        <h3>Mapped Learning Objectives</h3>
        {row.loGroups.length ? row.loGroups.map((lo) => (
          <article className="lo-card" key={lo.lo_id}>
            <div className="lo-heading">
              <div>
                <span>{lo.lo_id}</span>
                <strong>{lo.title}</strong>
              </div>
              {lo.missingTruc && <StatusBadge type="partially-covered">Missing TRUC</StatusBadge>}
            </div>
            <div className="truc-list">
              {lo.trucs.length ? lo.trucs.map((truc) => (
                <div className="truc-item" key={truc.truc_id}>
                  <CheckCircle2 size={16} />
                  <span><strong>{truc.truc_id}</strong> — {truc.title}</span>
                </div>
              )) : <div className="missing-item">No valid TRUC mapped</div>}
            </div>
          </article>
        )) : <div className="missing-item">No valid Learning Objective mapped</div>}
      </section>

      <section className="detail-section">
        <h3><AlertTriangle size={17} /> Warnings</h3>
        {row.warnings.length ? (
          <ul>{row.warnings.map((warning) => <li key={warning}>{warning}</li>)}</ul>
        ) : <p className="muted">No warnings found.</p>}
      </section>

      <section className="detail-section recommendation-section">
        <h3><Lightbulb size={17} /> Recommendations</h3>
        <ul>{row.recommendations.map((recommendation) => <li key={recommendation}>{recommendation}</li>)}</ul>
      </section>
    </aside>
  )
}
