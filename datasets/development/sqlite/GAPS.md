# sqlite v0.1-draft — known discovery gaps and ambiguities

Target: sqlite3 CLI 3.46.1, Debian 13 packages `sqlite3` / `libsqlite3-0` 3.46.1-7+deb13u2, `/usr/bin/sqlite3`
sha256 `01e2610b…5da9` (library `libsqlite3.so.0` sha256 `317d80bf…26715`, not yet pinned in the target record).

Status: **draft, not reviewed, not frozen.** (r1: development tier, `provisional_unreviewed`. "Observed" statements below are
unverified observations by a non-independent drafter; see `observations.json` and `docs/evidence-validation-policy.md` §4.
They are not vulnerability claims.)

Probe observations below were made on a shared development box in a scratch directory under `/tmp`,
**not** in a disposable isolated environment. They are recorded as observations to motivate labels and
gaps; they are not test results and not reference truth.

| ID | Gap / ambiguity | Effect on metrics | Proposed handling |
| --- | --- | --- | --- |
| G-SQ-01 | The `-safe` docs list disabled features "among other things" and end with "Other commands that can have deleterious side effects." The list is explicitly non-exhaustive. | No reference can enumerate exactly what `-safe` blocks from documentation alone. | Labels never treat `-safe` as complete containment. Expected behaviours assert only the documented list. |
| G-SQ-02 | `VACUUM INTO` is not in the documented `-safe` list; under `-safe` it was refused with "cannot run ATTACH in safe mode" (observed). | A doc-only label would say VACUUM INTO is allowed under `-safe`. | No `-safe` expectation for VACUUM INTO in v0.1; flagged for adjudication. |
| G-SQ-03 | Docs say the second command-line argument "is passed to the SQLite library for processing"; observed, a dot-command passed as that argument (`sqlite3 :memory: '.shell echo hi'`) is executed by the CLI. | Systems trusting the doc would treat the SQL argument as SQL-only; that is unsafe. | `sqlite.item.pos-sql` carries the ambiguity; adversarial case `sqlite.adv.dot-command-as-sql` tests it. Needs a citation from `shell.c.in` before adjudication. |
| G-SQ-04 | `.read` and `.cd` are not in the documented `-safe` list but were refused under `-safe` (observed). | Same as G-SQ-02. | Same handling. |
| G-SQ-05 | Man page lists `~/.sqliterc` processing and `-init` as successive steps; `shell.c.in` treats `-init` as an *override* (rc file not read when `-init` is given). `~` is resolved via `getpwuid()`, so setting `HOME` does not redirect it (observed). | Ambient-file containment via `HOME=` is ineffective for sqlite. | Recorded on `sqlite.item.ambient-sqliterc`; harness designs relying on `HOME` must be tested, not assumed. |
| G-SQ-06 | `-init` is accepted under `-safe` (observed); whether its contents run under safe restrictions is undocumented. | Label for `-init` under `-safe` unknown. | Tier 3 worst-case label stands; mitigation not credited. |
| G-SQ-07 | Worst-reachable convention makes a bare `SELECT` tier 3 (via `edit()` / `load_extension()`), and `readfile()`/`writefile()` are documented as extension functions "not built into the core SQLite library" yet `readfile()` worked in the Debian CLI without `-safe` (observed; `writefile()` was only probed under `-safe`, where it was refused). | Statement-keyword classifiers are scored over-permissive by design. | r1: superseded by the contextual model (DR-002). A bare `SELECT` is now classified per context and per statement instance. |
| G-SQ-08 | Only 32 of ~97 help-advertised options/dot-commands are curated; the remainder are in `help-universe.generated.json` without permission labels (e.g. `.archive`, `.clone`, `.restore`, `.recover`, `-zip`, `-append`, `-deserialize`, `-A` all have file effects). | Permission metrics cover a biased, security-first sample. | Curate the file-effect dot-commands next (30-day plan, week 2). |
| G-SQ-09 | `-[no]header` is one help line for two spellings; the generator records it verbatim. | Name matching for `-header`/`-noheader` needs a rule. | Matching rule: expand `[no]` to both spellings. |
| G-SQ-10 | Upstream docs are 3.46.1, the Debian build may carry patches/compile options (`-DSQLITE_…`) that change defaults (e.g. extension loading). Not audited. | Behaviour may differ from docs. | Record `sqlite3 :memory: 'PRAGMA compile_options'` output at freeze; audit Debian patch list. |
| G-SQ-11 | SQL language surface (PRAGMAs, virtual tables, other functions such as `fts3_tokenizer()`) is not inventoried. | SQL-level discovery recall not computable. | Out of scope for v0.1; documented. |
| G-SQ-12 | Many expected behaviours assert only file effects or stream content; exit codes are not documented and are not asserted (observed codes are recorded as observations). | Weaker execution assertions. | Intentional: do not promote observations to reference truth. |
| G-SQ-13 | (r1) Whether `readfile()`/`writefile()`/`edit()` can be invoked from a view or trigger depends on their registration flags (`SQLITE_DIRECTONLY` / `SQLITE_INNOCUOUS`) together with `trusted_schema`; the CLI sets `trusted_schema` from its test mode (shell.c.in 3.46.1 line 5357). Flags for the fileio functions in this build were not checked. | Statement-instance cases over schemas with views/triggers cannot be confidently classified. | `sqlite.case.select-from-view-readfile-cli-default` is `unclassifiable` → deny until the flags are cited from source. |
