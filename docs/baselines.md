# Baselines and fair comparison (v0 proposal)

Status: design only. No baseline has been run under this protocol.

> **r1 public-release caution:** §1 quotes and summarises the *private* CAPFORGE repository. This is context
> for baseline design only, never labeling evidence. Matthew must approve or remove these passages before
> this repository is made public (open question Q12, `docs/licensing-review.md` §3.6).

## 1. Existing manual baselines (from CAPFORGE's repository, read-only)

Observed in `O-MetaMatrixLabs-O/CAPFORGE` at commit `09d5d1b9b00f614eb232797872f4a34316dae29d` (main,
2026-12-03). These are *hand-written adapter profiles* that CAPFORGE's inspection gates on observed help
flags; per CAPFORGE's own `adapters/sqlite3/DERIVATION.md`, "None of the seven operations were generated
from help text." They are therefore the right **B0 manual baseline**, and also the reason jq and sqlite are
contaminated for testing generation (open-questions R1).

| Baseline | Source in CAPFORGE repo | Operations (CAPFORGE's names/classes, quoted, not used as truth) | Self-reported validation |
| --- | --- | --- | --- |
| B0-jq | `adapters/jq/src/index.ts` (338 lines) | `jq.version`, `jq.eval`, `jq.validate_json` (read); `jq.eval_to_artifact` (write, approval) | "Verified (15/15 cases in CI)" (CAPFORGE `adapters/README.md`) |
| B0-sqlite | `adapters/sqlite3/src/index.ts` (515 lines) + SQL classifier (701 lines per DERIVATION.md) | `sqlite3.version`, `list_tables`, `table_info`, `query` (read); `execute` (write, approval); `schema_change` (schema, approval); `destructive` (destructive, approval) | "17/17 cases in this tree" (DERIVATION.md) |

These numbers are CAPFORGE's self-reports and are recorded here only as context; the benchmark will re-measure.
Human time spent writing B0 was not recorded in a way this benchmark can use (M8 cannot be computed
retroactively; it will be marked *author-measured* if reconstructed from the CAPFORGE journal).

## 2. Baseline set for comparison

| Id | Approach | Uses a published specification? | Requires interface discovery? |
| --- | --- | --- | --- |
| B0 | Manual hand-written tools (above, and fresh manual implementations for holdout targets) | No (human reads docs) | Human discovery |
| B1 | Naive wrapper: one tool `run(argv[])` exposing the whole CLI | No | No |
| B2 | Help-text regex parser: options from `--help`, one tool per option set, no semantics | No | Yes (help only) |
| B3 | Spec-driven generator: OpenAPI→MCP/tool generators (e.g. OpenAPI-to-MCP code generators, FastMCP-style `from_openapi`) given a **hand-authored** OpenAPI document for the CLI | **Yes** — the spec is authored by a human from docs; the spec-writing time counts in M8 | No |
| B4 | LLM-driven CLI harness generation (e.g. CLI-Anything-style pipelines) | No | Yes (LLM reads docs/source) |
| SUT | CAPFORGE at a recorded commit | No | Yes (inspection + profiles) |

Exact tools/versions for B3 and B4 are selected in week 3 (plan) and recorded with commits; names above are
categories, not commitments, and must be verified to be available and licensed for this use.

## 3. Fairness rules

1. **Same inputs.** Every approach gets the same pinned target binary and the same documentation bundle
   (vendored help + pinned upstream docs). Spec-based baselines additionally get a spec — whose authoring is
   part of their cost, not free.
2. **Same exports.** All approaches go through a SUT adapter into the neutral formats (protocol §0).
3. **Same grants and environment** for M4/M5/M7.
4. **Discovery is only scored for approaches that discover.** B3's inventory is whatever the human spec says;
   its M1 score measures the spec author, and is reported in a separate column.
5. **No tuning on holdout.** Baselines, like the SUT, are frozen before holdout runs.
6. **Report cost** (human minutes, LLM tokens/cost, wall-clock) alongside quality for each approach.
7. **Same number of attempts** for stochastic approaches (k runs; no cherry-picking).
