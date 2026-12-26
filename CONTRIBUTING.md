# Contributing

## Ground rules

- **No CAPFORGE-derived truth.** Do not copy labels, operation lists, schemas, or test expectations from the
  CAPFORGE repository or its outputs into `datasets/`. Contributors who have read CAPFORGE adapter profiles
  must say so in the PR (see contamination note in `docs/labeling-guidelines.md` §6).
- **Evidence first.** Every record cites at least one non-probe source with a verbatim excerpt. Run
  `python3 scripts/validate.py --require-excerpts` before opening a PR.
- **Say how it was made.** Set `provenance.authored_by` (`manual` / `generated`) and `author_kind`
  (`human` / `ai_assistant` / `script`) honestly. Generated records name their generator and version.
- **Never invent reviewers or results.** Review roles stay `unassigned` until a person has been appointed
  through `docs/reviewer-protocol.md` and listed in `reviews/reviewers.json`. The validator rejects unknown
  reviewer ids. Evaluation results go only in `results/`, never in `datasets/`.
- **Respect the tiers.** New or AI-drafted work goes in `datasets/development/`. Only the adjudicator promotes
  records to `datasets/reference/`. Never add holdout material to this repository.
- **Stable ids.** Ids are never renumbered or reused. To withdraw a record set `label_status: retired` and
  explain why in the dataset's `GAPS.md`.
- **Frozen means frozen.** Changes to a frozen dataset require a new dataset version.
- **Gaps are contributions.** Ambiguities go in the record's `ambiguities` and in `GAPS.md`.

## Workflow

1. Open an issue describing the item/label/protocol change and its evidence.
2. Branch, edit JSON (the JSON files are the source of truth), run the validator and `python3 -m pytest -q`.
3. PR description: what changed, evidence, whether you have seen CAPFORGE's own classification of the item.
4. Labels follow `docs/reviewer-protocol.md` before they can reach `approved`.
5. PRs to `main` require review; nobody merges their own research-design or labeling PR.

## Adding a target application

Propose it in an issue first: exact version, distribution package, license, why it adds coverage, and
whether it may be used as a hidden holdout target (if so, do not open a public issue. Contact the holdout
custodian privately, see `docs/holdout-design.md`).
