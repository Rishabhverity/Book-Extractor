function SummaryCards({learningUnits,reviewSummary}){
    const totalMinutes = learningUnits.reduce((total, unit) => {
    return total + Number(unit.estimated_minutes || 0)}, 0)
    const averageMinutes =learningUnits.length > 0? totalMinutes / learningUnits.length: 0
    return(
        <section>
            <h2>Summary</h2>
            <div>
                <article>
                    <h3>Total Units</h3>
                    <p>{learningUnits.length}</p>
                </article>
                <article>
                    <h3>Ready</h3>
                    <p>{reviewSummary?.ready_units ?? 0}</p>
                </article>
                <article>
                    <h3>Warnings</h3>
                    <p>{reviewSummary?.warning_units ?? 0}</p>
                </article>
                <article>
                    <h3>Errors</h3>
                    <p>{reviewSummary?.errors_units ?? 0}</p>
                </article>
                <article>
                    <h3>Average Minutes</h3>
                    <p>{averageMinutes.toFixed(1)}</p>
                </article>
            </div>
        </section>
    )
}
export default SummaryCards