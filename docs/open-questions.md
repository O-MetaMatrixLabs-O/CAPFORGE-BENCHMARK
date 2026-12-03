# Open questions and unresolved research risks

## Decisions needed from the maintainer (Matthew)

| # | Question | Default proposed here |
| --- | --- | --- |
| Q1 | **License.** Apache-2.0 was chosen to match CAPFORGE (`apache-2.0`). Should datasets be under a separate data license (e.g. CC-BY-4.0 or CDLA-Permissive-2.0)? Vendored help text is from MIT (jq) and public-domain (SQLite) software. | Apache-2.0 for code; decide data license before freeze |
| Q2a | **r1 — Adjudicator reading.** I read "a separate adjudicator, even if the adjudicator is initially the same person only for disputed cases" as: a *different person* from the independent reviewer, engaged at first only for disputes and approval/freeze. Correct? | As read (`docs/reviewer-protocol.md` §1) |
| Q2b | **r1 — Recruiting.** Where to find the first independent reviewer and the adjudicator; budget; who approves the briefing text. Nobody has been contacted. | Matthew decides |
| Q2 | **Who are the labelers and adjudicator?** None exist yet. Can they be people outside MetaMatrix Labs? Budget? | Two external labelers + one adjudicator |
| Q3 | **Pre-registered thresholds** for H1–H6 (e.g. "over-permissive rate ≤ X", "no critical containment breach"). Who signs them off? | Matthew + one external reviewer, before freeze |
| Q4 | *(r1: resolved by Matthew's review → DR-002 contextual model; kept for the record)* **Worst-reachable convention** (bare `SELECT` = tier 3 in the sqlite CLI because `edit()`/`load_extension()` are reachable). Accept, or label per-statement and treat functions separately? | Accept; it reflects what an agent can actually reach |
| Q5a | **r1 — Holdout target and shortlist.** Approve publishing the shortlist (restic, Valkey, ImageMagick; `docs/holdout-design.md` §4) and a CAPFORGE development freeze on the shortlisted targets? | Yes; custodian may choose off-list |
| Q5b | **r1 — Custodian.** Who, and where their storage lives (outside the `O-MetaMatrixLabs-O` org). None exists. | Matthew decides |
| Q5 | **Holdout custodian and unseen target(s).** Must be someone not developing CAPFORGE. Candidate target types: another JSON/text CLI, another embedded DB CLI. | TBD |
| Q6 | **Where do result records live?** This repo (`results/`) vs a separate append-only results repo. | Separate repo or protected `results/` directory |
| Q7 | **Visibility.** The repo is created private to match the account's other repos. A public benchmark is more credible; when should it go public? | Public at first freeze |
| Q8 | **Security contact and disclosure timeline** for containment findings. | TBD |
| Q10 | **r1 — RP-1 reference policy.** Accept the fail-closed table (`docs/sqlite-contextual-labeling.md` §4), including `allow` only for ordinary reads with high/medium confidence and `require_approval` (not `deny`) for side-effecting reads? | As proposed |
| Q11 | **r1 — Hypothetical harness contexts.** Accept HS-SQL-1 / HS-JQ-1 as reference contexts (they are specifications, not tested harnesses), or require contexts to mirror a SUT's actual configuration? | Keep as specs; add SUT contexts per run |
| Q12 | **r1 — Public release.** Approve or remove the private-CAPFORGE quotations in `docs/baselines.md`; confirm third-party notices (`docs/licensing-review.md` §5). | Remove or approve before going public |
| Q13 | **r1 — Observations.** Should the sqlite observations (dot-command argument, `-init`/rc, `-safe` coverage) be reported upstream or only kept as benchmark gaps? Not claimed as vulnerabilities. | Keep as gaps until independently reproduced |
| Q9 | **AI-assisted labeling policy.** v0.1 records were drafted by an AI assistant. Should AI drafts be allowed at all as L1, or only humans? | Allowed as a draft only; two humans label blind |

## Research risks

| # | Risk | Mitigation (proposed) |
| --- | --- | --- |
| R1 | **Contamination.** jq and sqlite are CAPFORGE's development targets; CAPFORGE's hand-written profiles already encode knowledge of them. Public-split results cannot support generalization claims. | Holdout unseen target; report public-split results as development only |
| R2 | **Drafter contamination.** The v0.1 drafter read CAPFORGE's README and adapter summaries (for baselines.md) before labeling. Labels were derived from upstream docs, but exposure is real. | Blind human re-labeling before freeze (labeling-guidelines §6) |
| R3 | **Small n.** ~30 items/target → wide intervals; one item flips several points. | Report counts and intervals; avoid ranking claims |
| R4 | **Reference incompleteness.** Curated inventories are samples; precision depends on the generated help universe and FP adjudication. | Strata; FP adjudication without post-hoc re-scoring |
| R5 | **Taxonomy mapping bias.** Mapping CAPFORGE's classes (read/write/schema/destructive) onto effect tiers is a judgement that can favour or penalise the SUT. | Mapping table registered and reviewed before the run; publish sensitivity to alternative mappings |
| R6 | **Doc/behaviour conflicts** (G-SQ-02/03/04/05): documentation is not always the truth about the binary. | Conflicts block adjudication; resolved via upstream source citations |
| R7 | **Goodhart.** Once metrics are public, the SUT can be tuned to the public split. | Holdout; freeze before choosing SUT commit; record all commits evaluated |
| R8 | **Sandbox inadequacy.** M7 conclusions depend on the isolation actually working. | No M7 run before documented sandbox review; never on shared hosts |
| R9 | **Human-time study validity** (learning effects, small n, author participation). | Counterbalancing; external participants; author-measured times labelled as such |
| R10 | **Debian patches / build options** differ from upstream docs. | Record compile options and patch list at freeze |
| R11 | **Operation decomposition is subjective**; reference candidate operations may encode one design's preferences. | Match on reachable items, list accepted alternatives, report coverage separately from accuracy |
| R13 | **r1 — Shortlist disclosure** tells CAPFORGE developers which targets to avoid (or tune for). | Dev freeze + off-list option for custodian |
| R14 | **r1 — Context explosion.** Contextual labels multiply labeling work (58 contexts today, 7 hand-revised). | Migrated records keep one context until reviewed; add contexts that SUTs actually use |
| R15 | **r1 — Hypothetical contexts** may be mistaken for tested mitigations. | `status: specification` is the only allowed value; docs say "hypothetical, untested" |
| R12 | **Single maintainer org.** The benchmark and the SUT are owned by the same company. | External reviewers, public freeze tags, holdout custodian outside the CAPFORGE team |
