# Reviewer protocol (v0.2 proposal)

Status: **every role below is UNFILLED.** `reviews/reviewers.json` is empty on purpose. No record in this
repository has been reviewed by an appointed person. Every curated record was drafted by an AI assistant and
every generated record by a script, and all of them carry `label_status: provisional_unreviewed`. The
validator rejects any other status unless a registered reviewer has completed the primary labeling.

Decision record: `docs/decisions.md` DR-003.

## 1. Roles

| Role | Responsibility | Independence requirement |
| --- | --- | --- |
| **Primary independent labeler** | Labels every in-scope record from evidence alone, blind to existing labels (§4). | Did not develop CAPFORGE and did not author its adapters, profiles or tests. |
| **Secondary independent labeler** | Labels independently (a) every safety-critical record (`severity_if_underclassified` high/critical, every adversarial case, every context of a privileged or unclassifiable record) and (b) a random sample of the rest (§4.3). | Same as primary, and not the primary labeler. |
| **Adjudicator** | Resolves recorded disagreements (§6), and approves and freezes label versions (§7). | Did not develop CAPFORGE. Is not the primary or secondary labeler *for the record being adjudicated*. |

**Minimum staffing to start (Matthew's instruction):** find one technically competent independent reviewer
and a separate adjudicator. The adjudicator may at first be engaged only for disputed cases. This document
reads that as: the adjudicator is a *different person* from the reviewer, and their only duties at the start
are disputes plus the approval and freeze step. **This reading needs Matthew's confirmation** (open question
Q2a). Until a second labeler exists, safety-critical records cannot reach `approved` (the validator
enforces this through `secondary_required`).

Nobody fills a role until they have actually agreed to it and the registry entry is complete. No names,
affiliations, credentials or commitments are recorded in advance.

## 2. Qualification criteria (proposed)

Primary and secondary labelers:
- Have practical experience with at least one of the targets, or with the kind of target (JSON tools, SQL
  engines). The evidence is a short work sample, not a credential.
- Can read C source well enough to check claims against `shell.c.in` / jq sources at a pinned tag.
- Understand the effect taxonomy. Before starting, they label a calibration set of 10 records that the
  adjudicator has drawn from records not used in κ statistics. A labeler who disagrees with the calibration
  key on more than 3 of 10 is re-briefed and re-calibrated once.
- Have no stake in the outcome (§3).

Adjudicator: the labeler criteria, plus experience writing or reviewing security-relevant specifications.
Willing to record a written rationale for every decision.

## 3. Conflict-of-interest disclosure

Before appointment, each person completes the registry entry (`schemas/v0.2/reviewer-registry.schema.json`):

- Employment by, contracts with, or equity in MetaMatrix Labs LLC or a competitor.
- Contributions to CAPFORGE (code, adapters, profiles, tests, docs, design discussions).
- Exposure to CAPFORGE artefacts for the target being labeled (README, adapter summaries, outputs).
- Personal relationships with CAPFORGE developers.
- Any compensation tied to results.

A disclosure does not automatically disqualify. It is recorded, and the adjudicator decides whether the
person may label a given target. Prior exposure to CAPFORGE artefacts for a target disqualifies the person
from labeling that target blind. Each entry carries an `independence_attestation` that the person signs.
Disclosures are updated whenever circumstances change.

## 4. Independent labeling procedure

1. **Blind packet.** For each record, the labeler gets the subject (item name, form, target pin, and the
   context specification for permission records) and the pinned evidence sources. They do *not* get the
   existing labels, the AI-drafted text, other labelers' work, or any SUT output.
   `scripts/` will gain a packet generator (30-day plan, week 2).
2. **Labeling.** The labeler fills every field the schema requires, cites verbatim excerpts, and records
   unknowns rather than guessing. For permission records they label the five layers
   (`docs/sqlite-contextual-labeling.md`) for each context.
3. **Sampling for the secondary labeler.** All safety-critical records, plus a random 30% of the remainder
   [proposed]. The sample is drawn with a seed recorded in `reviews/log/` *before* primary labeling begins,
   and the seed is stored as `secondary_basis: random_sample` / `not_selected` on each record.
4. **Submission.** The labeler submits labels as a signed commit, or a signed file under `reviews/log/`,
   containing labels only, with no edits to dataset files. A maintainer then merges labels into records and
   sets `review.<role>` to `completed` with `reviewer_id`, `completed_on` and `review_log_ref`.
5. **The AI draft** is treated as one more comparison point and never as a labeler. Agreement between a
   human label and the AI draft is reported, but it does not count toward reaching approval.

## 5. Documenting disagreements

Every field-level difference between primary and secondary labels, and every difference between a human
label and the AI draft that the labeler flags, becomes a `disagreement-record` (`DIS-####`, schema
`disagreement-record.schema.json`) in `reviews/disagreements/`. The record holds:

- the record and field
- each party's value, the evidence cited, and their rationale
- status (`open`, `resolved`, `escalated`)

The record's `label_status` becomes `disputed`, and `review.disagreement_refs` lists the DIS ids. Agreement
statistics are computed *before* adjudication and published unchanged: Cohen's κ (quadratic-weighted) on
category, κ on per-effect presence, and raw agreement on item existence.

## 6. Adjudication procedure

1. The adjudicator reads the disagreement record and the cited evidence. They may consult additional pinned
   sources and must cite them.
2. They decide using the written guidelines. If the guidelines do not cover the case, the DIS record is set
   to `escalated` with `guideline_change_proposed`, the record stays `disputed`, and labels are not changed
   to fit.
3. The adjudication (decision, rule applied, evidence relied on, rationale, date) is written into the DIS
   record. The record becomes `adjudicated`.
4. Adjudications are never re-opened because of SUT results.

## 7. Label approval and version freezing

1. **Approval:** the adjudicator sets `approved` on records that are `adjudicated`, or whose primary
   labeling (and secondary labeling where required) is complete with no open disagreement. The approval is
   logged under `reviews/log/`.
2. **Promotion:** approved records are copied into `datasets/reference/<target>/` with
   `dataset_tier: reference`. The validator rejects anything else in that directory.
3. **Freeze:** the adjudicator and Matthew sign a freeze entry. The manifest gets `frozen: true`, the tag
   `<dataset>-v<version>`, the commit, and `content_sha256`, and the record statuses become `frozen`.
   Frozen versions are never edited. Corrections produce a new version that lists the superseded one.
4. Only frozen reference or holdout versions may be used in a formal evaluation (the `evaluation-result`
   schema enforces this).

## 8. Recruiting the first reviewer (next step, not done)

Matthew decides where to look. Options: an independent security researcher on contract, a university lab,
or an open call once the repository is public (Q7). Before contacting anyone, Matthew should approve the
budget (Q2) and the briefing text. This assistant has contacted no one.
