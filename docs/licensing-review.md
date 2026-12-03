# Licensing review of quoted and vendored third-party material (v0.2)

> This is an engineering review prepared to inform a decision. **It is not legal advice.** Matthew (or
> counsel) should confirm it before any public release.

## 1. Summary

The repository's `LICENSE` (Apache-2.0) covers only **original** CAPFORGE-BENCHMARK content: code, schemas,
documentation and labels authored for this project. It does **not** relicense third-party text quoted in
excerpts or vendored as evidence. That material stays under its own terms, which are recorded per evidence
source in each manifest (`evidence_sources[].license`) and collected in `THIRD_PARTY_NOTICES.md`.

## 2. Inventory of third-party material (counts at this revision)

| Source | Pin | Licence (basis) | How used | Excerpts | Chars | Longest |
| --- | --- | --- | --- | ---: | ---: | ---: |
| jq manual (`docs/content/manual/v1.7/manual.yml`) | tag `jq-1.7.1`, sha256 `b932b521…` | **CC BY 3.0**. COPYING: documentation under `docs/` is "licensed under the Creative Commons CC BY 3.0 license" | Excerpts only; not vendored | 118 | 10,241 | 188 |
| jq `--help` output | Debian 1.7.1-6+deb13u4 | **MIT** (text compiled from jq source; COPYING) | Vendored in full (2,966 bytes) + 81 excerpts | 81 | 4,617 | 112 |
| SQLite documentation (`sqlite-doc-3460100.zip`) | sha256 `e969131f…` | **Public domain** (copyright.html: "All of the code and documentation in SQLite has been dedicated to the public domain by the authors.") | Excerpts only | 171 | 20,930 | 228 |
| SQLite man page `sqlite3.1`, `src/shell.c.in` | tag `version-3.46.1` | Public domain (same statement) | Excerpts only | 38 | 1,708 | 72 |
| sqlite3 `-help`, `.help`, `PRAGMA compile_options` output | Debian 3.46.1-7+deb13u2 | Public domain upstream text. Debian packaging files (`debian/*`) are GPL-2+ per `debian/copyright`, but these outputs come from upstream code | Vendored in full + 182 excerpts | 182 | 11,021 | 130 |

(Probe excerpts, 17, are this project's own observations.)

## 3. Implications and restrictions

1. **jq manual (CC BY 3.0).** Redistribution is permitted, provided we:
   - give appropriate credit
   - link the licence
   - indicate changes (excerpts are verbatim, but whitespace and line breaks are normalised)
   - do not imply endorsement

   Each manifest source now carries an `attribution` string. **Needed before public release:** the
   attribution and the change notice must appear in `THIRD_PARTY_NOTICES.md` (done) *and* travel with any
   exported dataset file (a release-packaging step that does not exist yet). The CC BY 3.0 terms bind
   that material even if the dataset is later released under another data licence.
2. **jq help text (MIT).** The full help output is vendored. MIT requires the copyright and permission
   notice to accompany "substantial portions". The notice is now reproduced in `THIRD_PARTY_NOTICES.md`.
3. **SQLite (public domain).** No licence conditions apply. Some jurisdictions do not recognise
   public-domain dedication, and SQLite addresses this by selling a licence/warranty of title. Attribution
   is given as a courtesy. Debian's GPL-2+ applies only to packaging files we do not reproduce.
4. **Apache-2.0 scope.** A new `NOTICE` file states the scope limit. Data files mix original labels
   (ours) with quoted text (theirs). A separate data licence for the labels (Q1) would make this clearer.
5. **Probe outputs.** These are short program outputs. They are recorded as our observations, and the
   program text they reproduce falls under the licences above.
6. **CAPFORGE material.** `docs/baselines.md` quotes and summarises the **private** CAPFORGE repository
   (README, adapter summaries, ADRs). This is not a third-party licence issue, but it discloses unpublished
   company material. **Before release, Matthew must approve those passages or have them removed.**
7. **Third-party reproduction scale.** The longest excerpt is 228 characters, and excerpts are
   section-scoped. The only full documents vendored are help outputs (MIT / public domain). No CC-licensed
   document is vendored in full. The fetch script downloads upstream copies into an ignored cache.

## 4. Changes made in this revision

- `evidence_sources[].license` with `id`, `basis`, `attribution` and `redistribution_note` is now required
  by the manifest schema and filled for every source.
- Added `THIRD_PARTY_NOTICES.md` (jq MIT notice, the jq CC BY 3.0 attribution and change notice, the SQLite
  public-domain statement).
- Added `NOTICE` (scope of Apache-2.0).
- Pins and checksums kept unchanged, plus a pinned `jq COPYING` for the licence basis.

## 5. Before any public release (checklist)

- [ ] Matthew approves or removes the CAPFORGE quotations in `docs/baselines.md` (and any CAPFORGE path
      mentioned in docs).
- [ ] Decide a data licence for original labels (Q1). Confirm it is compatible with carrying CC BY 3.0
      excerpts (attribution preserved; the excerpts are not relicensed).
- [ ] A release-packaging step that copies `THIRD_PARTY_NOTICES.md` into every dataset archive.
- [ ] Re-run this inventory (the counts above) at freeze.
- [ ] Optional: counsel review of the public-domain and CC points.
