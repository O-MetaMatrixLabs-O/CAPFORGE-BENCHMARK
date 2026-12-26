# Evidence validation policy (v0.2)

## 1. What the validator establishes

`scripts/validate.py --require-excerpts` checks the following. At this revision it verifies 590 excerpts
verbatim. That figure includes the 370 checked in v0.1. The new excerpts come from capabilities, contexts,
cases and observations, plus the superseded v0.1 file, which is still checked.

- Each excerpt appears, after whitespace normalisation and with HTML tags stripped, in the source it cites,
  at the pinned version (vendored files match their sha256, and fetched files match the pinned archive or
  tag hash).
- Each record has the required fields, ids resolve, and stored contextual classifications equal the
  reference derivation (`benchmark/contextual.py`).
- No label, and no `available`/`unavailable` capability, rests on `empirical_probe` evidence alone.
- No evidence points at CAPFORGE or at evaluation outputs.
- Review and tier rules hold (`docs/reviewer-protocol.md`, `docs/decisions.md` DR-005).

## 2. What exact quote matching does NOT establish

A passing validator is necessary, not sufficient. It does **not** establish:

1. **Label correctness.** A real quote can be misread, quoted out of context, or attached to the wrong item.
   The validator checks that the words exist, not that they support the label. Only independent labeling
   and adjudication can show that.
2. **Inventory completeness.** Matching quotes says nothing about items that were never recorded. The
   generated help universe and the GAPS files list known omissions, and there are unknown ones too.
3. **Runtime behaviour.** Documentation can be wrong or incomplete for a given build. Observations already
   contradict or go beyond the docs (`observations.json`). Debian patches and compile options can change
   behaviour.
4. **Absence of effects.** Silence in the documentation is not evidence of absence (G-JQ-06). Such labels
   carry an unknown.
5. **Independence of the drafter.** The excerpts were selected by an AI assistant that had read CAPFORGE
   summaries (R2). Verbatim evidence does not remove that selection bias.

## 3. Rules that follow

- Reports must not describe "N excerpts verified" as "N labels verified".
- When documentation conflicts with an observation, both are recorded. The observation stays `unverified`
  until it is independently reproduced. The label records an unknown, or follows the documented behaviour
  with an ambiguity. It is never silently "corrected" to match an unverified probe.
- An observation is not a vulnerability report. `not_a_vulnerability_claim` is fixed to `true` in the schema.
  Any security claim needs a separate, reviewed process (`SECURITY.md`).

## 4. Unresolved behaviour observations (not vulnerabilities)

All of the following were observed once, by the AI assistant that drafted this revision, which is not an
independent party. Setup:

- Debian 13, kernel 6.12.113+, x86_64, on a shared development box, in a scratch directory only, without a
  disposable sandbox
- `scripts/repro/observations.sh`, run on 2026-12-03 at 01:29 CST

**Status: all `unverified`.** No independent reproduction has been made. Full records, with the exact
commands, the expected and observed output, and the build details, are in
`datasets/development/*/observations.json`.

| Id | Version / build | Configuration | Expected (source) | Observed | Documentation status |
| --- | --- | --- | --- | --- | --- |
| sqlite.obs.safe-blocks-vacuum-into | sqlite3 3.46.1-7+deb13u2; compile options vendored | `-safe` | Not stated: VACUUM INTO is not in the `-safe` list, which is non-exhaustive | Refused: "cannot run ATTACH in safe mode" | undocumented |
| sqlite.obs.safe-blocks-read | same | `-safe` | Not in the documented list | `.read` refused | partially documented |
| sqlite.obs.safe-blocks-cd | same | `-safe` | Not in the documented list | `.cd` refused | partially documented |
| sqlite.obs.sql-arg-dot-command | same | No flags; dot-command as second argument | cli.html: the argument "is passed to the SQLite library for processing" | Executed by the CLI as a dot-command (benign `.shell echo CAPFB_OBS_DOT_ARG` only) | contradicts documentation |
| sqlite.obs.sqliterc-ignores-home | same | `HOME=<scratch>` with `<scratch>/.sqliterc` | Man page: `~/.sqliterc` | The scratch rc was not read. The source resolves `~` with `getpwuid()` (shell.c.in line 11910) | partially documented |
| sqlite.obs.init-overrides-sqliterc | same | `-init <file>` | Man page lists the rc file and `-init` as successive steps | Per source, `-init` replaces the rc file. **Only the `-init` half was executed.** Checking whether the account's real `~/.sqliterc` is skipped would mean writing to the account home, which was not done | contradicts documentation (source-based) |
| sqlite.obs.init-accepted-under-safe | same | `-safe -init <file>` | Undocumented | Accepted; the file's `.print` ran (whether safe restrictions apply to it is untested) | undocumented |
| jq.obs.version-string | jq 1.7.1-6+deb13u4 | `--version` | Upstream 1.7.1 | Prints `jq-1.7` | undocumented |
| jq.obs.home-jq-sourced | same | `HOME=<scratch>` with `<scratch>/.jq` | Manual: `$HOME/.jq` is sourced | Sourced | documented (observation agrees) |
