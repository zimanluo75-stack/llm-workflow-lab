# Audit: verify claims against a draft and a release

A fictional bulletin was revised. Produce a fact-check record for a reader
deciding which rules to carry forward. Read the authority and version labels
before comparing values.

- Set lesson to "audit". Use fields task="check_release_facts" and
  scope="versioned_packet".
- Record active_version as a string, session_minutes as an integer, and
  effective_on as a month and calendar day without a year.
- Record draft_disagrees as a boolean about the allowance; cite both quoted
  allowances for this comparison.
- Treat the margin note as an unverified guess. If the release does not settle
  weekend applicability, record weekend_applicability in unknowns with reason
  "not_in_authoritative_source".
- Prefer the released bulletin for current rules. Use the draft as historical
  comparison only.
