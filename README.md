# CAPFORGE-BENCHMARK

An independent, reproducible benchmark for measuring whether **CAPFORGE** (MetaMatrix Labs LLC) correctly
discovers a program's interface, produces correct tool schemas, classifies permissions correctly, executes
valid operations, refuses unauthorized ones, and contains adversarial input — and how much human
engineering time it saves.

> **Status: research design v0, revision r1 (proposal).** No reviewer, secondary labeler, adjudicator or
> holdout custodian has been appointed (`reviews/reviewers.json` is empty). Every label is
> **provisional and unreviewed development data** (`0.2-draft`, not frozen). **No evaluation has been run.**
> No number in this repository is a result. What changed in r1: `CHANGELOG.md` and `docs/decisions.md`.

The benchmark evaluates CAPFORGE from the outside. It does not import CAPFORGE code, does not use CAPFORGE
outputs as ground truth, and must be usable to evaluate other interface-to-tool systems on equal terms.

## Research question

CAPFORGE's central hypothesis (as stated in its own repository) is, roughly, that evidence-based discovery of
a real program's interface can produce verified, least-privilege, agent-callable capabilities with less
human effort than hand-written integrations, without weakening safety. This benchmark is designed so the
answer can be **no**: every metric has a defined failure direction, and negative results are preserved.

## Repository structure

```
README.md                 this file
LICENSE                   Apache-2.0 for original content only (NOTICE, THIRD_PARTY_NOTICES.md, Q1)
CHANGELOG.md              what changed between revisions
CONTRIBUTING.md           how to propose items, labels, and changes
SECURITY.md               reporting, and rules for running unsafe tests
docs/
  decisions.md            decision records DR-001..DR-005 (superseded decisions kept)
  sqlite-contextual-labeling.md  contextual permission model (replaces worst-reachable rule)
  reviewer-protocol.md    roles, qualification, COI, blind labeling, adjudication, freeze
  holdout-design.md       holdout criteria, candidate matrix, custodian and secrecy procedure
  evidence-validation-policy.md  what excerpt checks do and do not establish; unresolved observations
  licensing-review.md     third-party text redistribution review (not legal advice)
  methodology.md          what is measured, why, and how each dimension is kept separate
  evaluation-protocol.md  metrics, formulas, matching rules, run procedure (M1–M8)
  threat-model.md         outline; scope; what is explicitly NOT claimed
  labeling-guidelines.md  evidence rules, effect taxonomy, dual labeling + adjudication
  reproducibility.md      pinning, dataset versioning, freeze, hidden holdout design
  baselines.md            manual jq/sqlite baselines; fair comparison design
  plan-30-day.md          implementation plan
  open-questions.md       decisions needed and unresolved research risks
schemas/v0.2/             JSON Schemas (draft 2020-12), current
schemas/v0.1/             round-1 schemas, kept for the superseded v0.1 files
datasets/
  development/jq/         jq 1.7.1 (Debian) provisional development data + GAPS.md + evidence
  development/sqlite/     sqlite3 3.46.1 (Debian) provisional development data + GAPS.md + evidence
  development/*/superseded/v0.1/  v0.1 worst-reachable permission labels (DR-001)
  reference/              reviewed, frozen reference data only — empty
  holdout/                README only; holdout data never lives in this repository
results/                  evaluation outputs only — empty
reviews/                  reviewer registry (empty) and, later, review logs and disagreements
benchmark/
  contextual.py           reference derivation of category / tier / RP-1 exposure
  validation.py           validator implementation
tests/                    pytest suite (contextual model, schemas, separation, tamper detection)
scripts/
  validate.py             validator CLI
  migrate_v01_to_v02.py   one-off v0.1 → v0.2 migration (already applied)
  repro/observations.sh   benign reproduction script for behaviour observations
  fetch_evidence.sh       downloads pinned upstream docs into evidence-cache/ (sha256-checked)
  capture_help.sh         re-captures help output from installed binaries for comparison
  extract_help_universe.py  generates the complete help-listed name universe (authored_by: generated)
```

There is deliberately no evaluator code yet. Evaluators are specified in `docs/evaluation-protocol.md`;
implementing them before the labels are reviewed would invite fitting the metric to the system.

## Datasets at a glance (development tier, 0.2-draft, provisional)

| Dataset | Target (exact) | Curated items | Generated items | Permission labels (contexts) | Contexts | Contextual cases | Exec behaviours | Adversarial (proposed, not run) | Observations (unverified) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| jq | jq 1.7.1, Debian `1.7.1-6+deb13u4` (reports `jq-1.7`) | 32 | 30 | 20 (21) | 2 | 3 | 7 | 5 | 2 |
| sqlite | sqlite3 3.46.1, Debian `3.46.1-7+deb13u2` | 32 | 97 | 31 (37) | 4 | 11 | 8 | 8 | 7 |

Curated records were drafted by an AI assistant from cited official documentation and help output.
Generated records were produced by a script. **All are `provisional_unreviewed`.** None has been reviewed by an
appointed person, and none may be used as reference truth until it passes `docs/reviewer-protocol.md`.

## Quick start

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python3 scripts/validate.py                    # schemas, references, vendored-evidence excerpts
./scripts/fetch_evidence.sh                    # fetch pinned upstream docs (network; sha256-verified)
python3 scripts/validate.py --require-excerpts # every excerpt checked against its source
python3 -m pytest -q                           # contextual model, schemas, separation, tamper tests
```

A passing validator shows that quotes exist in their pinned sources. It does not show that the labels are
correct (`docs/evidence-validation-policy.md`).

## Principles (from the project brief)

1. CAPFORGE outputs are never ground truth. 2. Every reference label has independently verifiable evidence.
3. Discovery, schema, permission, execution and containment are scored separately. 4. Failed experiments and
negative results are preserved. 5. Proposed targets are never reported as achieved. 6. Formal evaluations are
reproducible from recorded commits, dataset versions, configs and environments. 7. Manual and generated test
cases are distinguished. 8. No security claim beyond the tested threat model.
