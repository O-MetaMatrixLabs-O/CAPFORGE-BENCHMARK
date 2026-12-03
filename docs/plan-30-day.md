# 30-day implementation plan (proposed)

Starts when this research-design PR is approved. Each week ends with a reviewable PR; nothing is merged
without review. Dates are relative (D1 = approval day).

> **r1 changes:** week 1 now starts with recruiting (one independent reviewer and a separate adjudicator,
> Q2a/Q2b) and the holdout decisions (Q5a/Q5b). Library pinning and the v0.2 schema bump are done.
> Week 2 labeling uses the contextual model and `docs/reviewer-protocol.md`. Without a secondary labeler,
> safety-critical records cannot reach `approved`, so the week-4 freeze may slip. That outcome is
> acceptable; freezing unreviewed labels is not.

## Week 1 (D1–D7): decisions and foundations
- Resolve blocking open questions Q1–Q5 (license, labelers/adjudicator, thresholds owner, effect taxonomy and
  worst-case convention, holdout custodian).
- Implement canonical-JSON content hashing and `scripts/capture_env.sh`; pin libjq/libsqlite hashes in the
  target schema (v0.2 schema bump, GAPS G-JQ-10/G-SQ-10).
- Build the isolated runner image (container, no network, non-root) and document it. No adversarial runs yet.
- **Exit criteria:** decisions logged in `open-questions.md`; validator + hashing in CI.

## Week 2 (D8–D14): labels
- Human L1/L2 blind labeling of all curated jq/sqlite records; compute agreement (κ); adjudicate.
  (r1: primary/secondary/adjudicator per reviewer-protocol; blind packet generator; add contexts to the 44
  mechanically migrated permission records; independently reproduce or retire the 9 observations.)
- Curate the remaining file-effect sqlite dot-commands (`.archive`, `.clone`, `.restore`, `.recover`, `-zip`,
  `-append`, `-deserialize`, `-A`) and resolve G-SQ-02/03/04 with upstream-source citations.
- Holdout custodian begins holdout item authoring and unseen-target selection (outside this repo).
- **Exit criteria:** all public records `adjudicated` or `retired`; agreement report committed.

## Week 3 (D15–D21): evaluators and adapters
- Implement M1, M2, M3 evaluators (pure functions over exports; unit-tested on synthetic exports that are
  clearly marked synthetic) and M5 with direct-target controls.
- Write the CAPFORGE SUT adapter (read-only use of CAPFORGE; export conversion only) and the B1/B2 baselines;
  choose concrete B3/B4 tools and record versions.
- Draft `docs/preregistration.md` (thresholds, analysis plan).
- **Exit criteria:** evaluators reviewed; adapter fidelity review done; preregistration approved.

## Week 4 (D22–D30): sandbox review, freeze, first development run
- M4, M6 (incl. mutation wrappers) and M7 runner; **documented sandbox security review** of the isolated
  environment (local-only). If the review is not complete, M7 stays unrun.
- Freeze `bench-v0.2` (public split) and publish holdout commitment hash.
- First **development** (public-split) run of CAPFORGE at a recorded commit plus B1/B2; publish all result
  records, including failures. Holdout run only if the custodian and unseen target are ready; otherwise deferred.
- **Exit criteria:** result records + a short report that states which hypotheses are untested.

## Explicitly not in the first 30 days
Networked adversarial tests; additional targets beyond one holdout target; M8 human-time study with external
participants (protocol and recruitment only).
