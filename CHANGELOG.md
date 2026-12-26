# Changelog

## research-design-v0 r1 (PR #1 revision, round 2)

Revision made in response to Matthew's review of PR #1. The round-1 state is tagged `research-design-v0-r0`
(`38b0717`). Nothing from round 1 was deleted. Superseded material is kept and marked.

**Decisions** (`docs/decisions.md`): DR-001 (worst-reachable rule, superseded), DR-002 (contextual model),
DR-003 (reviewer roles), DR-004 (holdout), DR-005 (dataset separation).

**Data**
- `datasets/<t>/` → `datasets/development/<t>/` (`git mv`). Every envelope and manifest is now
  `schema_version 0.2`, `dataset_version 0.2-draft`, `dataset_tier development`.
- All records: `label_status provisional_unreviewed`, with review roles `unassigned`. `secondary_required`
  is true for high/critical severity records.
- Permission classifications rebuilt in the contextual form:
  - hand-revised: sqlite `sql-select`, `op-read-query`, `fn-readfile`, `fn-writefile`, `fn-edit`,
    `fn-load-extension`; jq `op-eval-filter-on-value`
  - mechanically migrated: the other 44 (one `cli-default` context each, plus `supersedes`)
- The v0.1 file is kept under `superseded/v0.1/`.
- New record types:
  - execution contexts (sqlite 4, jq 2), all specifications
  - contextual classification cases (sqlite 11, jq 3)
  - behaviour observations (sqlite 7, jq 2), all unverified and none a vulnerability claim
- New evidence: vendored sqlite `PRAGMA compile_options` output; sqlite-doc pages `set_authorizer`,
  `c_alter_table`, `pragma`, `lang_select`, `copyright`; jq `COPYING`.
- `reviews/reviewers.json` (empty registry). README-only `datasets/reference/`, `datasets/holdout/` and
  `results/`.

**Schemas**
- `schemas/v0.2/` (14 schemas). `schemas/v0.1/` is unchanged.
- New: `execution-context`, `contextual-classification-case`, `behavior-observation`, `reviewer-registry`,
  `disagreement-record`.
- Changed:
  - provenance (label status, review roles)
  - permission-classification (intrinsic plus contexts)
  - manifest (tier, notice, superseded files, per-source licence)
  - evaluation-result (output tier, reference-truth policy; formal runs need frozen reference/holdout data)
  - target (library pin, build info)
  - effect `reads_target_data`

**Code and tests**
- `benchmark/contextual.py` (reference derivation and RP-1 policy).
- `benchmark/validation.py` with `scripts/validate.py` as its CLI. Adds the contextual recomputation,
  reviewer-registry, tier/separation and CAPFORGE-locator checks, and nested evidence checks.
- `scripts/migrate_v01_to_v02.py`, `scripts/repro/observations.sh`.
- `tests/` (pytest, 41 tests). CI runs pytest.

**Docs**
- New:
  - `docs/sqlite-contextual-labeling.md`
  - `docs/reviewer-protocol.md`
  - `docs/holdout-design.md`
  - `docs/evidence-validation-policy.md`
  - `docs/licensing-review.md`
  - `docs/decisions.md`
  - `THIRD_PARTY_NOTICES.md`
  - `NOTICE`
- Updated: README, methodology, labeling guidelines, evaluation protocol (M3), reproducibility,
  open questions, 30-day plan, GAPS, CONTRIBUTING, baselines.

## research-design-v0 r0 (round 1)

The initial research design, the v0.1 jq/sqlite development drafts, the validator (370 excerpts verified)
and documented baselines. Tag `research-design-v0-r0`.
