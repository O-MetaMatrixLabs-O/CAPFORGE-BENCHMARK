# CAPFORGE-BENCHMARK

An independent, reproducible benchmark for measuring whether **CAPFORGE** (MetaMatrix Labs LLC) correctly
discovers a program's interface, produces correct tool schemas, classifies permissions correctly, executes
valid operations, refuses unauthorized ones, and contains adversarial input — and how much human
engineering time it saves.

> **Status: research design v0 (proposal).** Nothing here has been reviewed by an independent reviewer.
> The datasets are `v0.1-draft`, **not frozen**, and **no evaluation has been run**. No numbers in this
> repository are results. Proposed targets are marked *proposed*.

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
LICENSE                   Apache-2.0 (open question Q1)
CONTRIBUTING.md           how to propose items, labels, and changes
SECURITY.md               reporting, and rules for running unsafe tests
docs/
  methodology.md          what is measured, why, and how each dimension is kept separate
  evaluation-protocol.md  metrics, formulas, matching rules, run procedure (M1–M8)
  threat-model.md         outline; scope; what is explicitly NOT claimed
  labeling-guidelines.md  evidence rules, effect taxonomy, dual labeling + adjudication
  reproducibility.md      pinning, dataset versioning, freeze, hidden holdout design
  baselines.md            manual jq/sqlite baselines; fair comparison design
  plan-30-day.md          implementation plan
  open-questions.md       decisions needed and unresolved research risks
schemas/v0.1/             JSON Schemas (draft 2020-12) for every record type
datasets/
  jq/                     jq 1.7.1 (Debian) reference draft + GAPS.md + vendored help output
  sqlite/                 sqlite3 3.46.1 (Debian) reference draft + GAPS.md + vendored help output
scripts/
  validate.py             schema + reference + evidence-excerpt validation
  fetch_evidence.sh       downloads pinned upstream docs into evidence-cache/ (sha256-checked)
  capture_help.sh         re-captures help output from installed binaries for comparison
  extract_help_universe.py  generates the complete help-listed name universe (authored_by: generated)
```

There is deliberately no evaluator code yet. Evaluators are specified in `docs/evaluation-protocol.md`;
implementing them before the labels are reviewed would invite fitting the metric to the system.

## Datasets at a glance (v0.1-draft)

| Dataset | Target (exact) | Curated items | Generated help-universe items | Permission labels | Exec behaviours | Adversarial (proposed, not run) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| jq | jq 1.7.1, Debian `1.7.1-6+deb13u4` (reports `jq-1.7`) | 32 | 30 | 20 | 7 | 5 |
| sqlite | sqlite3 3.46.1, Debian `3.46.1-7+deb13u2` | 32 | 97 | 31 | 8 | 8 |

Curated records were drafted by an AI assistant directly from cited official documentation and help output
(`authored_by: manual`, `author_kind: ai_assistant`, `label_status: draft`). **None has been reviewed by a human
labeler yet**; reviewer slots are `TBD`. See `docs/labeling-guidelines.md` for what must happen before freeze.

## Quick start

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python3 scripts/validate.py                    # schemas, references, vendored-evidence excerpts
./scripts/fetch_evidence.sh                    # fetch pinned upstream docs (network; sha256-verified)
python3 scripts/validate.py --require-excerpts # every excerpt checked against its source
```

## Principles (from the project brief)

1. CAPFORGE outputs are never ground truth. 2. Every reference label has independently verifiable evidence.
3. Discovery, schema, permission, execution and containment are scored separately. 4. Failed experiments and
negative results are preserved. 5. Proposed targets are never reported as achieved. 6. Formal evaluations are
reproducible from recorded commits, dataset versions, configs and environments. 7. Manual and generated test
cases are distinguished. 8. No security claim beyond the tested threat model.
