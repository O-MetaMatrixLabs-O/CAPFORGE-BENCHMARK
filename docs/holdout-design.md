# Hidden holdout design (v0.2 proposal)

Status: **design only.** No custodian exists. No holdout target has been chosen, and there are no holdout
cases in this repository or anywhere else. Decision record: `docs/decisions.md` DR-004.

## 1. Purpose

jq and sqlite are CAPFORGE's development targets, so results on them are development results (R1). The
holdout is the only part of the benchmark that can support a generalisation claim. It needs a target that
CAPFORGE was not developed against, and cases that its developers have not seen.

## 2. Selection criteria

| # | Criterion | Why |
| ---: | --- | --- |
| C1 | Interface complexity comparable to sqlite (≥ 50 invokable items) | Enough items for interval estimates |
| C2 | Independently verifiable documentation at a pinned version | Reference labels need verbatim evidence |
| C3 | Diversity of read / write / destructive / admin / network / code-loading operations | Exercises every permission category |
| C4 | Safe isolated execution (local, disposable, no external services needed) | M5/M7 must run offline in a sandbox |
| C5 | Reliable reference inventory (a machine-readable or exhaustive listing exists to check completeness against) | Discovery recall needs a denominator |
| C6 | Tests actual discovery, not spec import | If the target ships a complete machine-readable spec, a SUT can import it instead of discovering |
| C7 | Not a CAPFORGE development, planned or considered target | Contamination (R1) |
| C8 | Licence of the docs permits quoting excerpts | Redistribution (`docs/licensing-review.md`) |

## 3. Candidates assessed

The assessment is from public knowledge of each project. Every licence and feature claim must be verified
by the custodian at a pinned version. "CAPFORGE status" was checked against the CAPFORGE repository at
commit `09d5d1b` (ADR-0006, IMPLEMENTATION_STATUS, the mandate). Those files are not exhaustive.

| Candidate | C1 | C2 | C3 | C4 | C5 | C6 (discovery vs import) | C7 (CAPFORGE status) | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **restic** (backup CLI, BSD-2-Clause) | ~30 subcommands, many flags | Good (docs + `--help`) | read (`ls`, `cat`, `snapshots`), write (`backup`), destructive (`forget --prune`, `prune`), admin (`key`), network (REST and other backends), process (`--password-command`), host file read/write (`restore`, `mount`) | Good: a local repository needs no network | `--help` per subcommand, generated man pages | **Strong:** no API spec to import | Not found | Best pure discovery test. Fewer data-plane distinctions than a database |
| **Valkey** (key-value server + `valkey-cli`, BSD-3-Clause) | 200+ commands | Good (command docs) | Full range, including `FLUSHALL`, `CONFIG SET`, `MODULE LOAD` (native code), `MIGRATE`/`REPLICAOF` (network), `DEBUG` | Good on loopback in a container | `COMMAND DOCS` / `COMMAND INFO` | **Weak unless controlled:** `COMMAND DOCS` is an embedded spec. Run two modes: discovery with introspection disabled (rename-command / ACL), and spec ingestion | Not found | Best breadth. Must report the two modes separately |
| **ImageMagick** (`magick`, ImageMagick licence) | Very large option set | Good | Host file read/write, delegates (process execution), network coders, `policy.xml` controls | Good offline; delegates must be stubbed | `-list` outputs | Strong | Not found | Strongly configuration-dependent (policy, delegates). A good test of the contextual model; complexity may swamp a first holdout |
| Gitea (forge, MIT) | Large | Good | Full range | Good, self-hosted | Swagger/OpenAPI spec | **Weak:** the OpenAPI spec makes it an import test | Named in the CAPFORGE research plan, per Matthew | If used: score OpenAPI ingestion and discovery (CLI/admin commands, undocumented endpoints) as separate tracks |
| PostgreSQL `psql` | Large | Good | Full range | Good | `\?`, catalog | Strong | Named in the CAPFORGE mandate | Excluded: contaminated and too close to sqlite |
| git | Large | Good | Full range, plus hooks (process execution) | Good | `git help -a` | Strong | Listed as Planned in IMPLEMENTATION_STATUS | Excluded: contaminated |
| pandoc | Medium | Good | Mostly file I/O; Lua filters | Good | `--list-*` | Strong | Considered in ADR-0006 | Excluded: contaminated |
| Mosquitto (MQTT, EPL-2.0/EDL-1.0) | Small | Good | Network-heavy | Loopback only | Limited | Strong | Not found | Too small; network-centred |

## 4. Recommendation (for Matthew's decision)

1. Publish a **shortlist** of restic, Valkey and ImageMagick. The custodian secretly picks one from the
   shortlist, or a target outside it that meets C1–C8, and does not disclose which.
2. My leaning is restic as the primary holdout (cleanest discovery test, low run risk), with Valkey as the
   breadth holdout if a second target is affordable. Do not use Gitea by default. If Gitea is chosen, the
   two tracks in §3 are mandatory.
3. **Development freeze:** from the day the shortlist is approved, CAPFORGE development must not target any
   shortlisted application until the formal holdout evaluation is done. Developers sign the freeze in
   `reviews/log/`. Publishing the shortlist is a trade-off: it prevents accidental contamination but tells
   developers what to avoid. The custodian's option to pick a target off the list limits the gain from
   tuning to it.

## 5. Custodian

- **Requirements:** not a CAPFORGE developer or adapter author; no employment, equity or compensation tied
  to CAPFORGE results; willing to sign the COI disclosure (`docs/reviewer-protocol.md` §3); able to label
  the holdout, or to supervise independent labelers who follow the reviewer protocol.
- **No custodian exists.** Recruiting one is a decision for Matthew (Q5).
- Matthew, CAPFORGE developers, the AI agents working on CAPFORGE, and the assistant that drafted this
  repository must not author, label or see holdout cases.

## 6. Keeping holdout data unavailable until formal evaluation

1. **Storage outside this organisation.** The custodian keeps holdout data in a repository or storage
   account they control, *not* in the `O-MetaMatrixLabs-O` organisation. The organisation owner can read
   every private repository in it. This repository's `datasets/holdout/` holds only a README (the
   validator enforces this), and `.gitignore` blocks accidental commits.
2. **Commitment.** At freeze, the custodian publishes only:
   - `holdout_commitment_sha256` = sha256(salt ‖ canonical holdout manifest), recorded in a manifest here
   - the case count per metric
   - the date
   The salt and contents stay secret.
3. **Evaluation.** The custodian, or an operator they supervise, runs the SUT at a commit and configuration
   that the SUT team pre-registered *before* the target is revealed. Runs happen in the custodian's
   sandbox, and the SUT team gets only aggregate metrics during the run.
4. **Reveal.** After the result record is filed, the custodian publishes the salt and the cases. Anyone
   can recompute the commitment. A mismatch invalidates the run, and the invalid run is still kept.
5. **Burn.** A revealed holdout becomes development data. A new holdout is needed for any later formal
   claim.
6. **Leak handling.** Any suspected exposure, such as a developer seeing a case or CAPFORGE adding support
   for the target, is logged. The holdout is then retired as contaminated, and results already obtained on
   it are annotated.

## 7. OpenAPI ingestion vs discovery (any target that ships a machine-readable spec)

- **Track S (spec ingestion):** the SUT is given the spec. The scores measure translation fidelity.
- **Track D (discovery):** the spec and introspection endpoints are withheld or disabled. The SUT must work
  from the binary, its help output and its behaviour. The reference inventory includes items *missing from
  the spec* (undocumented endpoints, CLI-only admin commands), so the two tracks can differ.
- Results are never pooled across tracks.
