function isMissing(value) {
  return typeof value !== "string" || value.trim() === ""
}

function isValidEmail(value) {
  if (typeof value !== "string") {
    return false
  }

  const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

  return emailPattern.test(value.trim())
}

function normalizeText(value) {
  return String(value || "")
    .trim()
    .toLowerCase()
    .replace(/\s+/g, " ")
}

export function validateSponsorIntake(data) {
  const sponsor = data?.sponsor

  const outcomes = Array.isArray(data?.business_outcomes)
    ? data.business_outcomes
    : []

  const sponsorPresent =
    sponsor !== null &&
    typeof sponsor === "object" &&
    !Array.isArray(sponsor)

  const sponsorFlags = []

  if (!sponsorPresent) {
    sponsorFlags.push("missing_sponsor")
  } else {
    if (isMissing(sponsor.name)) {
      sponsorFlags.push("missing_sponsor_name")
    }

    if (isMissing(sponsor.organization)) {
      sponsorFlags.push("missing_organization")
    }

    if (isMissing(sponsor.department)) {
      sponsorFlags.push("missing_department")
    }

    if (isMissing(sponsor.contact_name)) {
      sponsorFlags.push("missing_contact_name")
    }

    if (isMissing(sponsor.contact_email)) {
      sponsorFlags.push("missing_contact_email")
    } else if (!isValidEmail(sponsor.contact_email)) {
      sponsorFlags.push("invalid_contact_email")
    }
  }

  const sponsorStatus =
    sponsorFlags.length === 0 ? "ready" : "error"

  const titleCounts = {}

  outcomes.forEach((outcome) => {
    const normalizedTitle = normalizeText(outcome?.title)

    if (normalizedTitle !== "") {
      titleCounts[normalizedTitle] =
        (titleCounts[normalizedTitle] || 0) + 1
    }
  })

  const outcomeReviews = outcomes.map((outcome, index) => {
    const flags = []

    if (
      outcome === null ||
      typeof outcome !== "object" ||
      Array.isArray(outcome)
    ) {
      return {
        index,
        title: "Invalid outcome",
        status: "error",
        flags: ["invalid_outcome"]
      }
    }

    if (isMissing(outcome.title)) {
      flags.push("missing_title")
    }

    if (isMissing(outcome.description)) {
      flags.push("missing_description")
    }

    if (isMissing(outcome.success_metric)) {
      flags.push("missing_success_metric")
    }

    if (isMissing(outcome.priority)) {
      flags.push("missing_priority")
    }

    if (isMissing(outcome.target_audience)) {
      flags.push("missing_target_audience")
    }

    const normalizedTitle = normalizeText(outcome.title)

    if (
      normalizedTitle !== "" &&
      titleCounts[normalizedTitle] > 1
    ) {
      flags.push("duplicate_title")
    }

    const errorFlags = [
      "missing_title",
      "missing_description",
      "duplicate_title",
      "invalid_outcome"
    ]

    let status = "ready"

    if (flags.some((flag) => errorFlags.includes(flag))) {
      status = "error"
    } else if (flags.length > 0) {
      status = "warning"
    }

    return {
      index,
      title: outcome.title || "Untitled outcome",
      status,
      flags
    }
  })

  const readyOutcomes = outcomeReviews.filter(
    (outcome) => outcome.status === "ready"
  ).length

  const warningOutcomes = outcomeReviews.filter(
    (outcome) => outcome.status === "warning"
  ).length

  const errorOutcomes = outcomeReviews.filter(
    (outcome) => outcome.status === "error"
  ).length

  const duplicateOutcomes = outcomeReviews.filter((outcome) =>
    outcome.flags.includes("duplicate_title")
  ).length

  return {
    sponsorReview: {
      status: sponsorStatus,
      flags: sponsorFlags
    },

    outcomeReviews,

    summary: {
      sponsorPresent,
      totalOutcomes: outcomes.length,
      readyOutcomes,
      warningOutcomes,
      errorOutcomes,
      duplicateOutcomes
    }
  }
}