import ValidationBadge from "./ValidationBadge"
function SponsorDetailsPanel({ sponsor, sponsorReview }) {
  return (
    <section>
      <h2>Sponsor Details</h2>

      <p>Name: {sponsor?.name || "Not provided"}</p>

      <p>
        Organization: {sponsor?.organization || "Not provided"}
      </p>

      <p>
        Department: {sponsor?.department || "Not provided"}
      </p>

      <p>
        Contact name: {sponsor?.contact_name || "Not provided"}
      </p>

      <p>
        Contact email: {sponsor?.contact_email || "Not provided"}
      </p>

      <div>
        Status: <ValidationBadge status={sponsorReview.status} />
        </div>

      <p>
        Flags:{" "}
        {sponsorReview.flags.length === 0
          ? "None"
          : sponsorReview.flags.join(", ")}
      </p>
    </section>
  )
}

export default SponsorDetailsPanel