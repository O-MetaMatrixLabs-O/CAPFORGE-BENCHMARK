# reviews/

- `reviewers.json`: registry of appointed reviewers (schema `schemas/v0.2/reviewer-registry.schema.json`).
  **It is empty. No reviewer, secondary labeler or adjudicator has been appointed.**
- `log/` (created when the first review happens): signed review submissions, sampling seeds, approvals and
  freeze entries.
- `disagreements/` (created when needed): `DIS-####` disagreement records.

Procedure: `docs/reviewer-protocol.md`. The validator rejects any record whose `reviewer_id` is not in this
registry.
