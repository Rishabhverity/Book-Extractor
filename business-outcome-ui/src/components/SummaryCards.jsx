const cards = [
  ['Total Business Outcomes', 'totalBusinessOutcomes'],
  ['Covered BOs', 'covered'],
  ['Partially Covered BOs', 'partiallyCovered'],
  ['Uncovered BOs', 'uncovered'],
  ['LOs without TRUCs', 'losWithoutTrucs'],
  ['Invalid mappings', 'invalidMappings']
]

export default function SummaryCards({ summary }) {
  return (
    <section className="summary-grid" aria-label="Traceability summary">
      {cards.map(([label, key]) => (
        <article className="summary-card" key={key}>
          <span>{label}</span>
          <strong>{summary[key]}</strong>
        </article>
      ))}
    </section>
  )
}
