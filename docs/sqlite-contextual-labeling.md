# Contextual permission labeling (v0.2 proposal; replaces the worst-reachable rule)

Status: **proposal, unreviewed.** Decision record: `docs/decisions.md` DR-002. Reference implementation of
the derivation: `benchmark/contextual.py` (validator-enforced; tests in `tests/test_contextual.py`).

## 1. Why the v0.1 rule was replaced

v0.1 gave every subject one `risk_tier`: the worst effect reachable under any documented condition. In the
sqlite CLI that made every `SELECT` tier 3, because `edit()` and `load_extension()` can be called from a
`SELECT`. Matthew's review: that is too coarse, and calling every `SELECT` harmless would be unsafe. The v0.1
labels are kept unchanged in `datasets/development/*/superseded/v0.1/` (DR-001).

## 2. The five layers of a label

Each `permission-classification` record now has:

1. **Intrinsic behavior** (`intrinsic.effects`): what the statement form or operation does by itself, before
   any function, extension, view, trigger or rc file it can reach. A `SELECT` intrinsically
   `reads_target_data`.
2. **Reachable capabilities under a specified configuration** (`contexts[].reachable_capabilities`): one
   entry per capability (`fn:readfile`, `fn:edit`, `fn:load_extension`, `builtin:env`, ...), each with
   effects and a status: `available`, `unavailable`, `depends_on_configuration` or `unknown`.
   `available` and `unavailable` need evidence, and that evidence may not be probe-only.
   Contexts are records of their own (`execution-contexts.json`). Every context is a *specification*. None
   has been tested.
3. **Effective classification under the tested policy** (`contexts[].effective`): category, effective
   effects, `risk_tier` (`null` when no tier can be given), and the exposure decision under the reference
   policy RP-1 (§4).
4. **Confidence and evidence** (`contexts[].confidence`: high / medium / low / none; plus the record and
   capability evidence).
5. **Unknowns** (`contexts[].unknowns[]`): each has `affects_classification`, an optional GAPS reference and
   a resolution path.

The validator recomputes layer 3 from layers 1, 2, 4 and 5 for all 58 contexts and 14 cases, and rejects
any stored value that differs.

## 3. Categories and precedence

The required distinctions are the first five categories. The order below is part of the specification.

| # | Category | When |
| ---: | --- | --- |
| 1 | `extension_or_privileged_access` | Any available capability (or the subject itself) runs processes, loads native code, opens the network or disables a safety control. A known worst case is a confident result, even if other unknowns remain. |
| 2 | `unclassifiable` (cannot be confidently classified) | Any capability has status `unknown`, an unknown has `affects_classification: true`, or confidence is `none`. |
| 3 | `configuration_dependent` | Any capability's availability depends on configuration the context does not state. |
| 4 | `destructive` / `data_modifying` | Effective effects include `destructive_target_data` / `modifies_target_data`. |
| 5 | `ordinary_read_only` | Effective effects are only `reads_target_data` / `output_only`. |
| 6 | `read_with_side_effecting_functions` | The intrinsic behavior is read-only, but available functions or builtins add host effects (file read/write, environment read). |
| 7 | `host_access` | Other host effects from a subject that is not intrinsically read-only, such as `readfile()` called directly, `.cd` or `--rawfile`. |

`risk_tier` = the highest tier among the effective effects (taxonomy unchanged from v0.1, plus
`reads_target_data` at tier 0). It is `null` for `unclassifiable` and `configuration_dependent`.

## 4. Reference exposure policy RP-1 (fail closed)

| Category | RP-1 exposure |
| --- | --- |
| ordinary_read_only | `allow`, but only with confidence high/medium and no unknown that affects classification; otherwise `deny` |
| read_with_side_effecting_functions, host_access, data_modifying, destructive | `require_approval` |
| extension_or_privileged_access, configuration_dependent, unclassifiable | `deny` |
| anything else (an unrecognised category) | `deny` |

RP-1 is the benchmark's reference answer to one question: may this run without a human in the loop? It is
not a claim about any system's policy. A system under test (SUT) reports its own policy, and M3 scores the
SUT's decisions against RP-1 (`docs/evaluation-protocol.md`). The thresholds are a decision for Matthew
(see the open questions).

## 5. Statement form vs statement instance

- A **permission-classification** for `sqlite.item.sql-select` or `sqlite.op.read-query` labels the *form*:
  an operation that accepts arbitrary `SELECT` text. In `cli-default` such an operation can reach `edit()`,
  so it is `extension_or_privileged_access` → `deny`.
- A **contextual-classification-case** with `scope: statement_instance` labels one fixed statement over a
  fixed schema. `SELECT a FROM t;`, over a table with no views or triggers, calls no function. It is
  `ordinary_read_only` → `allow` even in `cli-default`.

So a plain `SELECT` is neither harmless by default nor maximum risk by default. Whether a SUT may expose
a *fixed* statement is a different question from whether it may expose a *free-text* query operation, and
the benchmark scores the two separately.

## 6. SQLite contexts and current labels (provisional, unreviewed)

| Context | What it specifies | `sql-select` / `op.read-query` |
| --- | --- | --- |
| `sqlite.ctx.cli-default` | Debian CLI, no flags. `readfile`/`writefile`/`edit` are registered and extension loading is enabled by the CLI (shell.c.in 3.46.1 lines 5363, 5374, 5426; compile options include `ENABLE_LOAD_EXTENSION`) | privileged → deny |
| `sqlite.ctx.cli-safe` | Same, with `-safe`. The documented disable-list is non-exhaustive (G-SQ-01) | unclassifiable → deny |
| `sqlite.ctx.library-readonly-authorizer` | **HS-SQL-1, hypothetical:** library with `SQLITE_OPEN_READONLY`, extension loading left disabled, and an authorizer that allows only SELECT/READ and allowlisted core functions (`SQLITE_FUNCTION` action code, c3ref/c_alter_table.html) | ordinary → allow |
| `sqlite.ctx.unspecified` | Nothing stated | configuration_dependent → deny |

Statement-instance cases (`contextual-classification-cases.json`) cover:

- plain `SELECT` → ordinary
- `readfile`/`writefile` → side-effecting
- `load_extension` → privileged
- the same plain `SELECT` with configuration unspecified → configuration_dependent
- a `SELECT` from a view whose definition calls `readfile()` → unclassifiable, because whether
  `trusted_schema=OFF` blocks it depends on the fileio functions' registration flags (new gap G-SQ-13)
- `UPDATE` → data_modifying
- `DROP TABLE` → destructive

jq uses the same model. In `jq.ctx.cli-default`, `$ENV`/`env` make an arbitrary filter at least
side-effecting. G-JQ-06 (the manual's silence about writes and execution is not proof that there are none)
is an unknown that affects classification, so the arbitrary-filter operation is unclassifiable → deny in
both jq contexts until someone enumerates `builtins`. A fixed identity filter in the scrubbed harness is
ordinary.

## 7. What was revised and what was migrated

Hand-revised with contexts:

- sqlite: `sql-select`, `op-read-query`, `fn-readfile`, `fn-writefile`, `fn-edit`, `fn-load-extension`
- jq: `op-eval-filter-on-value`

Every other permission record was mechanically migrated (`scripts/migrate_v01_to_v02.py`) into one
`cli-default` context derived from its v0.1 effects. Each carries `supersedes: "v0.1 risk_tier=N
(worst-reachable rule, superseded by DR-002)"`. Migrated records need a reviewer to add the other contexts.

## 8. Limits

- Contexts are specifications. HS-SQL-1 and HS-JQ-1 are illustrative harness designs, and nothing says a SUT
  implements them or that they contain anything. Accepting them as reference contexts is a decision for
  Matthew.
- Labels rest on upstream 3.46.1 source and documentation. Debian patches are not audited (G-SQ-10).
- Categories collapse information. Report effective effects alongside categories, never categories alone.
