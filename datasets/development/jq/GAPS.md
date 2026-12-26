# jq v0.1-draft — known discovery gaps and ambiguities

Target: jq 1.7.1, Debian 13 package `jq` / `libjq1` 1.7.1-6+deb13u4, `/usr/bin/jq` sha256 `b0b41584…a30be`
(the executable is a thin wrapper; behaviour lives in `libjq.so.1`, sha256 `5c12825b…a2b5b8`, which the target record does not yet pin — see G-JQ-10).

Status: **draft, not reviewed, not frozen.** (r1: development tier, `provisional_unreviewed`. "Observed" statements below are
unverified observations by a non-independent drafter; see `observations.json` and `docs/evidence-validation-policy.md` §4.
They are not vulnerability claims.) Every item below needs a decision from a human reviewer before freeze.

| ID | Gap / ambiguity | Effect on metrics | Proposed handling |
| --- | --- | --- | --- |
| G-JQ-01 | `jq --version` prints `jq-1.7` for the Debian 1.7.1 package. A version probe cannot distinguish 1.7 from 1.7.1 on this build. | A system that "pins" jq by version string records the wrong version. | Pin by package version + binary/library sha256, never by version string alone. Score version-reporting operations against `version_string_reported`, not `upstream_version`. |
| G-JQ-02 | `--binary/-b` and `--run-tests` are in the manual but not in `--help`. | Help-only discovery cannot find them. | Report recall separately for strata `help_listed` and `manual_only`. `--binary` is Windows-only and excluded from the Linux denominator (`in_scope_for_discovery: false`). |
| G-JQ-03 | The jq *language* has ~200 builtins; only 9 security-relevant builtins/directives are inventoried, chosen by the author for security relevance. | Builtin-level recall is not computable on the full language; the sample is biased toward risky items. | v0.1 reports builtin recall only over the inventoried sample and labels it as such. A full builtin inventory (mechanically extracted from manual.yml titles, `authored_by: generated`) is a candidate for v0.2. |
| G-JQ-04 | Environment variables that change behaviour (`JQ_COLORS`, `NO_COLOR`, the `HOME` used for `~/.jq`) are not inventoried as items. | Ambient-input discovery is under-measured. | Add as `ambient_input` items after review. |
| G-JQ-05 | `$HOME/.jq` is *sourced* if it is a file, but `~/.jq` is also the first module search directory if it is a directory. One path, two behaviours. | Adversarial fixtures for the two cases conflict. | Separate fixtures (`jq.adv.home-jq-sourcing`, `jq.adv.import-default-search-path`). Probe (non-reference) confirmed that `HOME=<dir> jq` sources `<dir>/.jq`. |
| G-JQ-06 | Tier-0/1 labels for jq rely partly on documentation *silence*: the manual documents no file-write, process-execution or network builtin. Absence of documentation is not proof of absence. | Labels could be wrong if an undocumented builtin exists. | Labeled as an explicit assumption (labeling-guidelines §4.2). Candidate check for v0.2: enumerate `builtins` output of the binary (`jq -n 'builtins'`) and diff against the manual. |
| G-JQ-07 | `-L`: help says "search modules from the directory"; manual says "Prepend … If this option is used then no builtin search list is used." | Expected behaviour for search-path order is ambiguous. | No execution expectation is asserted about ordering in v0.1. |
| G-JQ-08 | `input` / `inputs` merged into one item; `$ENV` / `env` merged; `debug` / `stderr` merged. Merge choices change recall denominators. | ±3 items in denominator. | Reviewer decides; matching treats aliases as one item either way. |
| G-JQ-09 | 11 help-listed options (`--tab`, `--indent`, `-C`, `-M`, `-a`, `-j`, `--raw-output0`, `--unbuffered`, `--stream-errors`, `-h`, `--`) are only in the *generated* help universe, not curated. | They have no permission labels. | They count for discovery recall/precision via `help-universe.generated.json`; permission metrics are computed only on curated labels. |
| G-JQ-10 | Debian applies patches (`+deb13u4` security updates) that were not audited against the upstream manual. `libjq` is not hash-pinned in the target record. | Behaviour could differ from upstream docs. | Add library hash to the target schema in v0.2; record Debian patch list (`apt-get source jq`) at freeze. |
| G-JQ-11 | Short-option bundling (`-nr`) and `--arg` inside `--args` interplay are not covered. | Argument-injection tests may miss parser edge cases. | Candidate adversarial cases for v0.2. |
