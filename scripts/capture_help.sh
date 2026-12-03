#!/usr/bin/env bash
# Re-capture vendored help-output evidence from the installed targets and print hashes.
# Compare against datasets/development/*/manifest.json; a mismatch means the installed target differs.
set -euo pipefail
OUT=${1:-/tmp/capfb-capture}
mkdir -p "$OUT"
jq --help > "$OUT/jq-help.txt" 2>&1 || true
sqlite3 -help > "$OUT/sqlite3-help.txt" 2>&1 || true
sqlite3 -batch :memory: .help > "$OUT/sqlite3-dothelp.txt" 2>&1 || true
sqlite3 :memory: "PRAGMA compile_options;" > "$OUT/sqlite3-compile-options.txt" 2>&1 || true
{ jq --version; sqlite3 -version; sha256sum "$(command -v jq)" "$(command -v sqlite3)"
  dpkg-query -W jq libjq1 sqlite3 libsqlite3-0 2>/dev/null || true; } > "$OUT/versions.txt"
sha256sum "$OUT"/*.txt
