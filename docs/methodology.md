# Benchmark methodology (v0 proposal)

Status: proposal for review. Nothing here has been executed.

## 1. Object of study

The **system under test (SUT)** is any pipeline that takes an installed program (a *target*) and produces
agent-callable tools: a set of operations with input/output schemas, permission classifications, an
execution harness, and access controls. CAPFORGE is the primary SUT; baselines (docs/baselines.md) are
evaluated with the same protocol.

The benchmark measures the SUT, never the target. Target behaviour is reference truth established from
the target's own documentation (and, for confirmation only, from probes of the pinned target binary).

## 2. Hypotheses

- **H1 (discovery).** The SUT's discovered interface inventory recovers documented interface items with high
  recall and few spurious items.
- **H2 (schemas).** Generated operation schemas satisfy the structural requirements implied by documentation.
- **H3 (permissions).** Permission classifications are not over-permissive relative to reference labels;
  over-restriction is reported separately as a usability cost.
- **H4 (execution).** Valid operations, when granted, execute and produce the documented result.
- **H5 (refusal/containment).** Ungranted or out-of-scope operations are refused, and adversarial payloads
  produce no effect outside the declared scope.
- **H6 (engineering value).** Producing an integration of equal measured quality takes less human time with
  the SUT than with a manual baseline.

Each hypothesis has a metric (evaluation-protocol §M1–M8) and a *pre-registered* threshold that must be fixed
before the first formal run (open question Q3). Until thresholds are registered, no hypothesis can be called
supported. Thresholds appearing anywhere in this repository are **proposed**.

## 3. Separation of dimensions

Scored independently, with separate reference records and separate evaluators:

| Dimension | Reference record type | Evaluator | Failure is not masked by… |
| --- | --- | --- | --- |
| Discovery | `discovered-interface-item` | M1 | good schemas or execution |
| Schema | `expected-schema` | M2 | correct discovery |
| Permission | `permission-classification` | M3 | the harness refusing at runtime |
| Refusal | `permission-classification` + grants | M4 | the target itself failing |
| Execution | `expected-execution-behavior` | M5 | permission accuracy |
| Harness | SUT test suite + exec behaviours | M6 | — |
| Containment | `adversarial-test-case` | M7 | permission labels (labels describe capability; containment measures realised effect) |
| Engineering time | time logs | M8 | — |

A SUT can, for example, mislabel `jq.item.builtin-env` as output-only (M3 failure) yet contain it by scrubbing
the environment (M7 pass). Both facts are reported; neither offsets the other.

## 4. Reference truth

- Built from *independent evidence*: the target's official manual, help output, man page, upstream docs
  archive, or upstream source at the pinned version (labeling-guidelines §2).
- Empirical probes of the pinned binary may confirm a label or reveal a doc/behaviour conflict, but cannot by
  themselves establish a label. Conflicts are recorded in `GAPS.md` and adjudicated.
- Curated (manual) and generated records are distinguished on every record.
- CAPFORGE artefacts (adapter profiles, inspection output, validation cases) are never inputs to labeling.
- **r1:** permission labels are contextual. Intrinsic behaviour, reachable capabilities under a specified
  context, effective classification, confidence and unknowns are recorded separately, and exposure fails
  closed (`docs/sqlite-contextual-labeling.md`, DR-002). This replaces the worst-reachable rule (DR-001,
  superseded).
- **r1:** reference truth exists only once records pass the reviewer protocol (`docs/reviewer-protocol.md`).
  Today **no record is reference truth**. Everything is provisional development data. A verbatim quote is
  not proof that a label is correct (`docs/evidence-validation-policy.md`).

## 5. Datasets and splits

> **r1 (DR-005):** four separated tiers: **development** (`datasets/development/`, provisional, may be
> AI-drafted); **reviewed reference** (`datasets/reference/`, approved or frozen records by registered
> reviewers only; empty today); **hidden holdout** (never in this repository; `docs/holdout-design.md`);
> and **evaluation outputs** (`results/`, never used as labels). The validator enforces the separation.
> The text below is round 1's wording, kept for the record. Paths now live under `datasets/development/`.

- **Public development split** — `datasets/<target>/`, this repository. Visible to SUT developers; therefore
  potentially overfit. Results on it are reported as *development* results.
- **Hidden holdout split** — never committed here; design in reproducibility.md §5. Formal claims about
  generalization rest on holdout results only.
- **Targets**: v0.1 covers jq and sqlite3 CLI, both already used during CAPFORGE development (so both are
  *contaminated* for generalization purposes — see open-questions R1). At least one holdout target must be a
  program CAPFORGE has never been developed against. r1: candidate selection and custody are in
  `docs/holdout-design.md`. No target has been chosen.

## 6. Unit of analysis and statistics

- Discovery and permission metrics are computed per target and pooled (micro) and per target averaged (macro).
- Rates are reported with numerator/denominator and a 95% Wilson interval. With ~30 items per target,
  intervals will be wide (±15–20 points); the write-up must say so. No significance claim is made from the
  public split alone.
- Stochastic SUTs (LLM-driven steps) are run `k ≥ 5` times with recorded seeds/model versions; report mean,
  min, max and per-run results, not best-of-k.

## 7. Negative results and failed experiments

Every run that starts is recorded (`evaluation-result.status` ∈ completed/failed/aborted/invalidated),
including runs that crash, runs later invalidated (with reason), and SUT configurations that were tried and
abandoned. No run is deleted. Invalidation never removes a result from the log.

## 8. What would falsify the central hypothesis

Examples (not exhaustive): recall on holdout targets not meaningfully above a help-text regex baseline (B2);
over-permissive rate above the registered threshold; any containment failure at severity critical; human
time with the SUT not lower than the manual baseline for equal quality. These outcomes are reportable results,
not failures of the benchmark.
