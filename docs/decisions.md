# Decision records

Original research decisions are not deleted. A replaced decision is marked **superseded** and points to its
replacement. The original text stays readable at tag `research-design-v0-r0` (commit `38b0717`).

## DR-001: Worst-reachable permission tier (v0.1). **Superseded by DR-002**

- *Decision (round 1):* one `risk_tier` per subject, equal to the highest tier among all effects reachable
  under any documented condition. Mitigations such as `-safe` did not lower it. A bare sqlite `SELECT` was
  tier 3 in the CLI.
- *Why superseded:* Matthew's review (PR #1, round 2) found it too coarse. It cannot tell a plain query
  from one that calls `edit()`, and the opposite simplification (every SELECT is harmless) is unsafe.
- *Kept:* `datasets/development/*/superseded/v0.1/permission-classifications.json` (still validated against
  `schemas/v0.1/`). Each migrated v0.2 record has a `supersedes` field giving its v0.1 tier.

## DR-002: Contextual permission model, fail-closed exposure (v0.2)

- *Decision:* each label has five layers (intrinsic behaviour; capabilities reachable under a specified
  context; effective classification under the reference policy; confidence and evidence; unknowns), and a
  category from an ordered list. Exposure under RP-1 fails closed: unknown, configuration-dependent and
  unclassifiable cases are denied. Details: `docs/sqlite-contextual-labeling.md`.
- *Status:* proposed, unreviewed. RP-1 thresholds and the hypothetical harness contexts (HS-SQL-1, HS-JQ-1)
  need Matthew's acceptance.

## DR-003: Reviewer roles

- *Decision:* three roles: a primary independent labeler, a secondary independent labeler (all
  safety-critical records plus a sample of the rest), and an adjudicator. Qualification, COI, blind
  labeling, disagreement records, adjudication, and approval/freeze are as in `docs/reviewer-protocol.md`.
  All roles are unfilled. All existing labels are `provisional_unreviewed`.
- *Replaces:* round-1 labeling-guidelines §5 ("L1/L2 TBD"). That text stays in the guidelines, marked
  superseded.
- *Interpretation to confirm:* Matthew's minimum is one technically competent independent reviewer plus a
  separate adjudicator, who is initially engaged only for disputed cases.

## DR-004: Holdout

- *Decision:* use a new target CAPFORGE was not developed against, chosen and held by a custodian outside
  CAPFORGE development and outside this GitHub organisation. Holdout data is committed to only by hash.
  Spec ingestion and discovery are separate tracks. Design and candidate matrix: `docs/holdout-design.md`.
- *Replaces:* reproducibility.md §5 option (a), "held-out items for jq and sqlite". Those are now at most a
  secondary, development-adjacent split, because both targets are contaminated.

## DR-005: Dataset and output separation

- *Decision:* `datasets/development/` holds provisional or AI-drafted data. `datasets/reference/` holds only
  approved or frozen records by registered reviewers. `datasets/holdout/` holds no case data in this
  repository. `results/` holds only evaluation outputs. No SUT classification is imported as truth
  (`independent_of_capforge: true`, a CAPFORGE locator scan, and
  `reference_truth_policy.sut_outputs_used_as_reference: false`). The validator enforces all of this, and
  `tests/test_separation.py` tests it.
- *Replaces:* round 1's single `datasets/<target>/` tree. The files were moved with `git mv`, so history is
  preserved.
