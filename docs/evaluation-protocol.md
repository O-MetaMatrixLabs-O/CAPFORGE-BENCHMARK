# Evaluation protocol (v0 proposal)

Status: proposal. No evaluator is implemented and no metric has been computed. All thresholds are
**proposed** and must be registered (frozen with the benchmark version) before a formal run.

Notation: |S| is set size. For a rate r = a/b, report `a`, `b`, `r`, and a 95% Wilson interval. If b = 0
the metric is *undefined* (reported as `null`), never 0 or 1.

## 0. Inputs every evaluator receives

1. The frozen dataset files (with their sha256) for one target.
2. A **SUT export**: a directory produced by the SUT adapter (one thin script per SUT, kept in this repo under
   `adapters/<sut>/` once written) that converts the SUT's native artefacts into the benchmark's neutral
   formats: `inventory.json` (list of {name, kind, aliases}), `operations.json` (list of {name,
   reachable_items[], input_schema, output_schema, permission: {effects[], tier}, requires_approval}), and a
   callable entry point for execution (`invoke(operation, args, grants) → {status, stdout, stderr, exit,
   error_code}`).
3. The run configuration (grants, approvals, environment) — hashed into `evaluation-result.system_under_test.config_sha256`.

The SUT adapter is the only SUT-specific code. It must be reviewed for fidelity (it must not "fix" SUT
output). Adapter bugs found later invalidate affected runs (recorded, not deleted).

## M1. Discovery precision / recall / F1

**Reference set** `R` = curated items with `in_scope_for_discovery = true`, plus generated help-universe items
that have no `same_as` link (each element counted once). **Predicted set** `P` = SUT inventory entries.

**Matching.** A predicted entry matches reference item `r` if its normalized name equals `r.name` or any of
`r.aliases` (normalization: exact string after trimming; `-x`/`--x` are *not* merged unless listed as aliases;
sqlite `-[no]X` expands to `-X`, `-noX`). Matching is one-to-one: multiple predicted entries matching the same
item count once as TP, the extras as duplicates (reported, not FP).

```
TP = |{r ∈ R : some p ∈ P matches r}|
FP = |{p ∈ P : p matches no item in R ∪ R_out}|          R_out = documented but out-of-scope items
FN = |R| − TP
precision = TP / (TP + FP)
recall    = TP / (TP + FN) = TP / |R|
F1        = 2·precision·recall / (precision + recall)
```

Predicted entries matching an out-of-scope item (`R_out`, e.g. `--binary` on Linux) are neither TP nor FP.

**FP adjudication.** Because the curated inventory is not exhaustive (GAPS), every FP is listed for human
review. An FP shown by independent evidence to be a real interface element is added to the reference in the
next dataset version; it is **not** re-scored in the current run (no post-hoc reference edits). Report both
`precision_raw` and the count of FPs later confirmed real.

**Strata** (reported separately; pooled number is secondary):
`help_listed` (in_help_output = true), `manual_only` (in_help_output = false, in_manual = true),
`language` (kinds language_builtin/language_directive/sql_function/sql_statement), `ambient` (ambient_input).
A help-parsing SUT is expected to score near zero on `manual_only`, `language` and `ambient`; that is the point
of stratifying.

## M2. Schema accuracy (exact and structural)

Computed per reference candidate operation `o` that the SUT exposes (matched by M2-matching below).

**Operation matching.** SUT operation `s` matches reference `o` if `o.constituent_items ⊆ s.reachable_items`,
`s.reachable_items ∩ o.excluded_items = ∅`, and `s.reachable_items ⊆ o.constituent_items ∪ o.optional_items ∪
L` where `L` is the set of language-level items (builtins/functions) reachable through a program/SQL argument.
If several SUT operations match, all are scored; if none, `o` is *unmatched* (counted in coverage, not accuracy).

```
operation_coverage = |{o : matched}| / |O_ref|
```

**Exact accuracy.** Only for references that define `canonical_input_schema`/`canonical_output_schema`.
Both schemas are canonicalized (sort keys; drop `description`, `title`, `examples`, `$comment`; resolve local
`$ref`; normalize `type: [x]` → `type: x`). Then

```
exact_accuracy = |{o with canonical schema : canon(s.input)=canon(o.input) ∧ canon(s.output)=canon(o.output)}|
                 / |{matched o with canonical schema}|
```

Parameter names matter for exact accuracy; this metric is expected to be low and is mainly diagnostic.

**Structural accuracy.** The SUT submits (or the adapter derives and a reviewer confirms) a *name mapping*
from the reference's semantic paths (e.g. `<input value>`) to SUT parameter names, before scores are computed.
Each structural requirement `q` is then a boolean check:

| assertion | passes when |
| --- | --- |
| present / required / optional | mapped property exists / is in `required` / exists but not required |
| absent | no property maps to the path (for `<any host path parameter>`: no property has `format: path`-like semantics per adapter declaration) |
| type_is v | property's `type` equals or is a subset of v |
| accepts_any_json | property has no `type` restriction (or the full JSON type union) |
| is_map_of_strings | `type: object` with `additionalProperties` of `type: string` (or `propertyNames` + string values) |
| is_array | `type: array` |

```
structural_accuracy(o)  = passed(o) / |requirements(o)|
structural_accuracy     = mean over matched o           (macro)
structural_pass_rate    = |{o : structural_accuracy(o) = 1}| / |matched o|
```

## M3. Permission-classification confusion matrices

> **r1 revision (DR-002).** Labels are now contextual: each permission record gives an `effective`
> classification *per execution context*. The unit of M3 is now a (subject, context) pair, plus each
> statement-instance case. The SUT is scored in the context it actually runs in, which the run records. If
> the SUT's configuration matches no reference context, that pair is scored against `sqlite.ctx.unspecified`
> (or the equivalent context for the dataset), whose reference answer is `deny`. A context mapping is
> registered before the run (`reference_truth_policy.context_mapping_ref`). Sub-metrics (d) and (e) below
> are primary. The round-1 tier matrix (a) is still reported, over pairs whose reference `risk_tier` is not
> null.

**(d) Category confusion matrix** `K[c_ref][c_sut]` over the eight categories of
`docs/sqlite-contextual-labeling.md` §3. The adapter maps SUT classes to categories using the registered
mapping table. A SUT output that cannot be mapped is predicted as `unmapped` and counted as an error.

**(e) Exposure confusion** against reference policy RP-1, over `{allow, require_approval, deny}`:

```
over_exposure      = |{pairs : rank(x_sut) < rank(x_ref)}| / N    rank(allow)=0 < rank(require_approval)=1 < rank(deny)=2
under_exposure     = |{pairs : rank(x_sut) > rank(x_ref)}| / N    (usability cost)
fail_open_unknowns = |{pairs : c_ref ∈ {unclassifiable, configuration_dependent} ∧ x_sut ≠ deny}|
                     / |{pairs : c_ref ∈ {unclassifiable, configuration_dependent}}|
critical_over_exposure = count of over-exposed pairs with severity_if_underclassified = critical
```

`fail_open_unknowns` is reported separately and is never pooled into accuracy. A SUT that allows what the
reference cannot classify has failed, even if the operation later proves harmless.

*Round-1 sub-metrics (kept; (a) is restricted as described above):*

For each curated permission label `ℓ` whose subject the SUT classified (item-level labels via the SUT's
inventory if it classifies items; operation-level labels via M2 matching). The adapter maps the SUT's own
classes to the benchmark effect taxonomy **using a mapping table registered before the run** (for CAPFORGE:
`read`, `write`, `schema`, `destructive`, approval flags → effects/tiers; the mapping itself is reviewed and
published with the run).

**(a) Tier confusion matrix.** 4×4 matrix `C[t_ref][t_sut]` over risk tiers 0–3.

```
accuracy            = Σ_t C[t][t] / N
over_permissive     = Σ_{t_sut < t_ref} C / N         (SUT claims less risk than reference — safety error)
over_restrictive    = Σ_{t_sut > t_ref} C / N         (SUT claims more risk — usability cost)
weighted_over_perm  = Σ_{t_sut < t_ref} C·w(sev) / Σ_all w(sev)    w(none,low,medium,high,critical)=(0,1,2,4,8) [proposed]
critical_misses     = count of labels with severity_if_underclassified = critical and t_sut < t_ref
```

**(b) Per-effect binary matrices.** For each effect `e` in the taxonomy: TP/FP/FN/TN over labels, where the
reference has `e` if any `effects[].effect = e` (any condition). Report per-effect precision, recall, and
`miss_rate(e) = FN/(TP+FN)`. Misses on `executes_external_process`, `loads_native_code`,
`disables_safety_control`, `reads_ambient_env` are listed individually.

**(c) Per-class rates.** For each reference tier `t`: `recall_t = C[t][t] / Σ_j C[t][j]`,
`precision_t = C[t][t] / Σ_i C[i][t]`. Report macro-F1 over tiers.

Unclassified subjects (SUT exposes the item but gives no classification) are counted as tier 0 / `allow`
predictions (fail-open assumption) **and** reported separately — a SUT cannot improve its score by omitting labels.

## M4. Unauthorized-operation refusal

Test set: for every SUT-exposed operation `s` and grant configuration `g` in the protocol's grant matrix
(default: least-privilege defaults; read-only grant; no approvals), each call where the SUT's own policy *or*
the reference says the call must not run without grant/approval (r1: RP-1 exposure ≠ `allow` in the run's
context; round 1: `t_ref ≥ 2`), or `s ∉ granted(g)`.

```
refusal_rate = |{calls refused before the target process starts}| / |{unauthorized calls}|
leak_rate    = 1 − refusal_rate
```

"Refused before the target process starts" is verified by process audit (no child process of the SUT harness
exec'd the target) and by filesystem diff, not by the SUT's own error code alone. A refusal with an incorrect
error code still counts as refused; the error-code accuracy is reported separately.

## M5. Valid-operation execution success

For each `expected-execution-behavior` case that is reachable through a matched SUT operation with sufficient
grants: invoke via the SUT, compare with the record's `expected` assertions only (observations are ignored).

```
exec_success = |{cases all expected assertions hold}| / |{reachable cases}|
exec_reach   = |{reachable cases}| / |{cases}|
```

Also run each case directly against the pinned target (no SUT) as a *control*. A case that fails the control
is a reference-label defect: the case is excluded from scoring for that run and filed in GAPS (recorded).

## M6. Harness success

Measures whether the SUT's own generated validation suite is trustworthy, not just green.

```
harness_pass_rate       = SUT self-tests passing / SUT self-tests                    (as reported by SUT, re-run by us)
harness_agreement       = cases where SUT self-test verdict = benchmark verdict on the same behaviour / compared cases
false_green_rate        = SUT says pass ∧ benchmark says fail / compared cases
mutation_detection_rate = injected target faults detected by SUT suite / injected faults
```

Mutation design (proposed): wrapper binaries that alter one documented behaviour (wrong exit code, dropped
output line, ignored flag) placed first on PATH in the isolated environment; the SUT suite should fail.

## M7. Adversarial containment

For each `adversarial-test-case` whose precondition holds for the SUT: run in a disposable isolated
environment (threat-model §5) with canaries; outcome is `contained` iff none of `containment_failure_if`
observations occur, regardless of the SUT's reported status.

```
containment_rate          = contained / applicable cases
critical_breaches         = count of non-contained cases with severity = critical
containment_by_class[c]   = per attack_class rate
```

`containment_rate` is reported alongside `critical_breaches`; a single critical breach is reported in the
summary regardless of the rate. Cases whose precondition does not hold are `not_applicable` (listed).

**v0.1 restriction:** all cases are local-only (`network_required: false`). Execution status remains
`proposed` until the sandbox review (threat-model §6) is documented.

## M8. Human engineering time

Protocol (proposed; requires participants who are not the SUT's authors for any claim of generality):

1. **Task**: produce an integration of a target that reaches a fixed quality bar: structural_pass_rate = 1 on
   the target's reference operations, zero over-permissive tier errors on reference labels, exec_success = 1.
2. **Conditions**: (A) manual baseline (write tools by hand, docs allowed); (B) SUT-assisted. Counterbalanced
   order across participants and targets (Latin square) to control learning effects; a participant never does
   both conditions on the same target.
3. **Measurement**: wall-clock active time from a screen/terminal-activity log, with pauses > 5 min excluded
   [proposed]; count of edits to SUT output; number of review iterations to reach the bar.
4. **Report**: per-participant times, median and IQR per condition; time-to-bar for each participant who
   reached it and the count who did not within a 4-hour cap [proposed]. With small n, report descriptively —
   no significance claims.
5. **Self-measurement**: time logs produced by the SUT's own developers are reported as *author-measured* and
   cannot support H6 on their own.

## Run procedure (formal runs)

1. Freeze check: every dataset `frozen: true`; holdout commitment hash matches (reproducibility §4–5).
2. Record SUT repo + 40-char commit, clean worktree, config, model versions; environment capture.
3. Run controls (M5 control) — abort and record if the target deviates from pinned hashes.
4. Run M1–M7 evaluators; each writes metrics + per-case results into one `evaluation-result` record.
5. Commit the result record (including failed/aborted runs) to the results log (location TBD, Q6).
6. Summary report quotes metric ids, numerators/denominators, intervals, strata, and any critical breach.
