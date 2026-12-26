# Third-party notices

CAPFORGE-BENCHMARK's `LICENSE` (Apache-2.0) applies to original content only. The following third-party
material is quoted (as `excerpt` fields in `datasets/`) or vendored (`datasets/*/*/evidence/`) under its own
terms. The per-source details are in each `manifest.json` (`evidence_sources[].license`). See
`docs/licensing-review.md` (not legal advice).

## jq documentation (CC BY 3.0)

Excerpts from the jq manual (`docs/content/manual/v1.7/manual.yml`, tag `jq-1.7.1`, https://github.com/jqlang/jq),
by Stephen Dolan and the jq contributors, are used under the Creative Commons Attribution 3.0 licence,
https://creativecommons.org/licenses/by/3.0/. **Changes:** short passages are extracted and their whitespace
and line breaks normalised. No wording is changed. No endorsement by the jq project is implied.

## jq program text (MIT)

`datasets/development/jq/evidence/jq-1.7.1-deb13-help.txt` and its excerpts reproduce output of jq 1.7.1.

```
jq is copyright (C) 2012 Stephen Dolan

Permission is hereby granted, free of charge, to any person obtaining
a copy of this software and associated documentation files (the
"Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish,
distribute, sublicense, and/or sell copies of the Software, and to
permit persons to whom the Software is furnished to do so, subject to
the following conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

## SQLite (public domain)

Excerpts from the SQLite 3.46.1 documentation (`sqlite-doc-3460100.zip`), the `sqlite3.1` man page and
`src/shell.c.in` (tag `version-3.46.1`), and the vendored sqlite3 help and compile-option outputs, are from
SQLite. In its own words: "All of the code and documentation in SQLite has been dedicated to the public domain
by the authors." (https://www.sqlite.org/copyright.html). Attribution is given as a courtesy.

## Debian packaging

The targets were the Debian 13 packages `jq` 1.7.1-6+deb13u4 and `sqlite3` 3.46.1-7+deb13u2. No Debian
packaging files (`debian/*`, GPL) are reproduced.
