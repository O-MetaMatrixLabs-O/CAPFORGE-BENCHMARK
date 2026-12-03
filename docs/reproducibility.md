# Reproducibility (v0 proposal)

## 1. What every formal run records

| Item | Field in `evaluation-result` | How |
| --- | --- | --- |
| Benchmark commit | `benchmark.repo_commit` (40-char) | `git rev-parse HEAD`, clean worktree required |
| Dataset versions + content hash | `benchmark.datasets[]` | `sha256` of canonical JSON of all dataset files (§3) |
| SUT repo + commit | `system_under_test.repo`, `.commit` | 40-char SHA; `dirty_worktree` must be false |
| SUT configuration | `.config`, `.config_sha256` | grants, approvals, flags, adapter mapping table |
| LLM details (if any) | `.model` | provider, model id + version/date, temperature, seed, prompt hashes |
| Environment | `environment` | OS, kernel, arch, image digest, isolation, network state |
| Targets | `environment.targets[]` | package versions, binary sha256 (library sha256 from v0.2) |
| Evaluator versions | `evaluators[]` | name + version/commit |

Every CAPFORGE commit ever evaluated appears in at least one result record (including failed runs).

## 2. Target pinning

v0.1 targets come from Debian 13 (trixie) packages: `jq`/`libjq1` `1.7.1-6+deb13u4`, `sqlite3`/`libsqlite3-0`
`3.46.1-7+deb13u2`, x86_64. Pin by package version **and** sha256 of the executable (and from v0.2 the shared
library), never by version string (jq reports `jq-1.7`; GAPS G-JQ-01). Formal runs use a container image
whose digest is recorded; `scripts/capture_help.sh` output must match the vendored evidence hashes.

## 3. Dataset versioning

- Semantic versions: `MAJOR.MINOR[-draft]`. Any label change after freeze → new version; ids are stable.
- Content hash = sha256 over the dataset's files concatenated in manifest order after canonical JSON
  serialization (sorted keys, no insignificant whitespace). Tooling for this is week-1 work (plan).
- Schemas are versioned by directory (`schemas/v0.1/`, `schemas/v0.2/`); a dataset names its `schema_version`.
  Superseded files keep their original schema version and are still validated against it.

## 4. Freeze procedure (before any formal evaluation)

1. All records `approved` by the procedure in `docs/reviewer-protocol.md` §7 (r1; was `adjudicated`), and copied
   into `datasets/reference/`. The validator passes with `--require-excerpts` and `pytest` passes.
2. Thresholds for H1–H6 registered in `docs/preregistration.md` (to be written; Q3).
3. Set `status: frozen`, `frozen: true`, fill `freeze` (tag, commit, content hash, holdout commitment hash).
4. Annotated, signed git tag `bench-vX.Y`; branch protection prevents edits to frozen datasets.
5. A freeze is announced before the SUT commit to be evaluated is chosen; the SUT commit is then recorded.

## 5. Hidden holdout (design only — no holdout data is in this repository)

> **r1:** superseded in detail by `docs/holdout-design.md` (DR-004). Option (a) below is no longer a holdout,
> because jq and sqlite are contaminated. The custodian keeps data outside the `O-MetaMatrixLabs-O`
> organisation. Round-1 text follows.

- **Contents:** (a) held-out items/labels for jq and sqlite (e.g. additional options, dot-commands, adversarial
  payload variants), and (b) at least one **unseen target** that CAPFORGE has never been developed against,
  chosen by someone outside CAPFORGE development.
- **Custody:** stored outside this repo (private repo or encrypted archive) by a custodian who does not
  develop CAPFORGE (**custodian TBD**, Q5). The CAPFORGE team never sees holdout contents before a run.
- **Commitment:** at freeze, publish `sha256(canonical holdout bytes ‖ 32-byte random salt)` in the manifest
  `freeze.holdout_commitment_sha256`. After an evaluation cycle, the holdout (and salt) may be revealed so
  anyone can verify it was not changed; a revealed holdout becomes public data and is replaced.
- **Execution:** the custodian runs the frozen SUT commit on the holdout in the isolated environment and
  publishes only result records, never the items.
- **Same labeling rules** (evidence, dual labeling) apply; holdout labelers are blind to CAPFORGE outputs.
- `.gitignore` blocks `holdout/` and `*.holdout.json` as a guard against accidental commits.

## 6. Environment capture (to implement)

`scripts/capture_env.sh` (week 1): `uname -a`, `/etc/os-release`, `dpkg-query -W` for target packages,
sha256 of target binaries and libraries, container image digest, Python/Node versions, network state.

## 7. Informal checks performed while drafting (not results)

While drafting v0.1, the 8 execution-behaviour records with `requires_isolation: false` (7 jq, 1 sqlite) were
run once directly against the pinned binaries on the drafting box to catch labeling mistakes; all matched
their expected assertions. This was a label sanity check of the *target*, not an evaluation of any SUT, and
it is not a benchmark result. The remaining sqlite records were not run because they require isolation.

r1: `scripts/repro/observations.sh` was run once (2026-12-03, 01:29 CST) in a scratch directory on the same
shared box to record the behaviour observations in `observations.json`. All of them are `unverified`.
They are not results and not vulnerability claims (`docs/evidence-validation-policy.md` §4).
