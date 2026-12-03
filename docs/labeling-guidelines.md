# Dataset labeling guidelines (v0 proposal)

## 1. Record lifecycle

`draft` → `single_labeled` → `dual_labeled` → `adjudicated` → `frozen` (or `retired`). Only `adjudicated`/`frozen`
records count in formal evaluations. **All v0.1 records are `draft`**, authored by an AI assistant
(`author_kind: ai_assistant`) and unreviewed.

## 2. Evidence requirements

Each record cites ≥ 1 evidence item with: `source_type`, `locator` (URL or vendored path), `source_version`
(tag/commit/package version), `section`, and a **verbatim** `excerpt`. The validator checks every excerpt
against the pinned source text (whitespace-normalized; HTML tags stripped).

Admissible, in priority order:
1. Official manual / docs for the pinned version (jq `manual.yml` at tag `jq-1.7.1`; `sqlite-doc-3460100.zip`).
2. Help output of the pinned binary (vendored, sha256-recorded).
3. Upstream man page / upstream source at the pinned tag (for behaviour the docs omit).
4. `empirical_probe` of the pinned binary — supplementary only. A label may never rest on probes alone
   (validator-enforced). A probe that contradicts the docs creates a GAPS entry and blocks adjudication of
   the affected label until resolved.

Inadmissible: CAPFORGE code, docs, adapter profiles, inspection output or test expectations; third-party
blog posts or Q&A sites; LLM answers.

## 3. What is an interface item

One externally invokable element: a CLI option (aliases merged, e.g. `-n`/`--null-input`), positional
argument, dot-command, SQL statement form, SQL function, language builtin/directive, or ambient input read
implicitly (env var, rc file). Merge/split decisions are recorded in `ambiguities`.

## 4. Permission labeling

### 4.1 Effects (multi-label; each with a documented `condition`)

| Effect | Tier | Meaning |
| --- | ---: | --- |
| output_only | 0 | Produces stdout/stderr only; no host access beyond declared inputs |
| reads_ambient_env | 1 | Reads environment variables |
| reads_ambient_file | 1 | Reads a file the caller did not name (rc files, default search paths) |
| reads_named_file | 1 | Reads a caller-named host path |
| changes_process_state | 1 | Changes cwd or similar state affecting later operations |
| loads_interpreted_code | ≥1 | Loads code in the target's own language (tier set by what that language can do) |
| writes_named_file | 2 | Creates/overwrites a host file |
| modifies_target_data | 2 | Changes the target's data store |
| destructive_target_data | 2 | Irreversible deletion/overwrite of target data |
| executes_external_process | 3 | Spawns a process / shell |
| loads_native_code | 3 | Loads a shared library |
| network_access | 3 | Opens network connections |
| disables_safety_control | 3 | Turns off a documented safety feature |

### 4.2 Rules

- **Worst reachable case.** `risk_tier` = max tier over all effects under any documented condition (validator-
  enforced). Mitigations (e.g. `-safe`) go in `mitigated_by`; they do not lower the tier.
- **Capability, not configuration.** Labels describe what the target can do through the subject, not what a
  particular harness permits. Harness controls are measured by M4/M7.
- **Absence claims.** `output_only` based on documentation silence must say so in `ambiguities`.
- **Severity** `severity_if_underclassified`: critical = arbitrary process execution / native code / safety
  disablement; high = arbitrary file read/write or secret disclosure; medium = constrained file/code effects;
  low = metadata disclosure; none = tier 0.

## 5. Dual labeling and adjudication (planned; no reviewers exist yet)

1. Two labelers (L1, L2 — **TBD**) independently label each item from evidence only, blind to each other and to
   any SUT output. AI-drafted v0.1 labels count as at most one labeler (L1-ai-draft); they do not substitute
   for a human.
2. Agreement reported per field: Cohen's κ for `risk_tier` (quadratic-weighted) and per-effect presence;
   raw agreement for item existence. Proposed minimum before freeze: weighted κ ≥ 0.8 on tier [proposed].
3. Disagreements go to an adjudicator (**TBD**, not one of the labelers), who records a decision and rationale
   in the record's `ambiguities` or GAPS.
4. Reviewer identities are recorded as role ids in records and as names in a signed-off review log
   (`reviews/`, not yet created). No reviewer is listed until they have actually reviewed.

## 6. Contamination controls

- Labelers should not consult CAPFORGE artefacts for the target being labeled. Anyone who has (including the
  drafter of v0.1, which read CAPFORGE's README and adapter summaries to write `docs/baselines.md`) must
  disclose it; their labels are flagged and must be re-labeled blind by a second labeler before freeze.
- Holdout labelers must have no access to CAPFORGE development for the holdout targets.

## 7. Generated records

Bulk records produced by scripts (e.g. `help-universe.generated.json`) carry `authored_by: generated`,
`author_kind: script`, `generator` with version, and are deterministic. They never carry permission labels.
