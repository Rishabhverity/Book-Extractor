import { useState } from "react"

import sampleData from "./sample-data/sponsor_intake.json"
import { validateSponsorIntake } from "./utils/ValidateSponsorIntake"

import JsonInputPanel from "./components/JsonInputPanel"
import SummaryCards from "./components/SummaryCards"
import SponsorDetailsPanel from "./components/SponsorDetailsPanel"
import BusinessOutcomeTable from "./components/BusinessOutcomeTable"
import ExportButtons from "./components/ExportButtons"

import "./App.css"

function App() {
  const [sponsorData, setSponsorData] = useState(sampleData)

  const reviewResult = validateSponsorIntake(sponsorData)

  const outcomes = Array.isArray(sponsorData?.business_outcomes)
    ? sponsorData.business_outcomes
    : []

  return (
    <main>
      <h1>Sponsor Intake Review UI</h1>

      <JsonInputPanel onDataLoaded={setSponsorData} />

      <SummaryCards summary={reviewResult.summary} />

      <SponsorDetailsPanel
        sponsor={sponsorData?.sponsor}
        sponsorReview={reviewResult.sponsorReview}
      />

      <BusinessOutcomeTable
        outcomes={outcomes}
        outcomeReviews={reviewResult.outcomeReviews}
      />
      <ExportButtons
        sponsorData={sponsorData}
        reviewResult={reviewResult}
      />
    </main>
  )
}

export default App