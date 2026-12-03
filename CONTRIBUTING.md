# Contributing

## Ground rules

- **No CAPFORGE-derived truth.** Do not copy labels, operation lists, schemas, or test expectations from the
  CAPFORGE repository or its outputs into `datasets/`. Contributors who have read CAPFORGE adapter profiles
  must say so in the PR (see contamination note in `docs/labeling-guidelines.md` §6).
- **Evidence first.** Every record cites at least one non-probe source with a verbatim excerpt. Run
  `python3 scripts/validate.py --require-excerpts` before opening a PR.
- **Say how it was made.** Set `provenance.authored_by` (`manual` / `generated`) and `author_kind`
  (`human` / `ai_assistant` / `script`) honestly. Generated records name their generator and version.
- **Never invent reviewers or results.** Reviewer fields stay `TBD` until a named person has actually
  reviewed. Evaluation results are never committed to `datasets/`.
- **Stable ids.** Ids are never renumbered or reused. To withdraw a record set `label_status: retired` and
  explain why in the dataset's `GAPS.md`.
- **Frozen means frozen.** Changes to a frozen dataset require a new dataset version.
- **Gaps are contributions.** Ambiguities go in the record's `ambiguities` and in `GAPS.md`.

## Workflow

1. Open an issue describing the item/label/protocol change and its evidence.
2. Branch, edit JSON (the JSON files are the source of truth), run the validator.
3. PR description: what changed, evidence, whether you have seen CAPFORGE's own classification of the item.
4. Labels follow the dual-labeling protocol before they can reach `adjudicated`.
5. PRs to `main` require review; nobody merges their own research-design or labeling PR.

## Adding a target application

Propose it in an issue first: exact version, distribution package, license, why it adds coverage, and
whether it may be used as a hidden holdout target (if so, discuss privately — see `docs/reproducibility.md` §5).
