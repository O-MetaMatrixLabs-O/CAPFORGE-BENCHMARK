#!/usr/bin/env bash
# Download non-vendored evidence sources into evidence-cache/ and verify sha256.
# Read-only with respect to the system: no installs, no execution of downloaded content.
set -euo pipefail
cd "$(dirname "$0")/.."
C=evidence-cache
mkdir -p "$C/jq" "$C/sqlite"
fetch() { # url dest sha256
  if [ ! -f "$2" ]; then curl -sSfL --proto '=https' -o "$2.part" "$1" && mv "$2.part" "$2"; fi
  echo "$3  $2" | sha256sum -c --quiet || { echo "SHA256 MISMATCH: $2" >&2; exit 1; }
}
fetch https://raw.githubusercontent.com/jqlang/jq/jq-1.7.1/docs/content/manual/v1.7/manual.yml "$C/jq/manual.yml" b932b521e1cca60f3d50803bb546e1bd6502613f7b5f8109bb3e5485a450bb8d
fetch https://www.sqlite.org/2024/sqlite-doc-3460100.zip "$C/sqlite/sqlite-doc-3460100.zip" e969131f93ca79fbc64d57724a1035735881555a52600dbe69c69eab72c9fcd1
fetch https://raw.githubusercontent.com/jqlang/jq/jq-1.7.1/COPYING "$C/jq/COPYING" 10e974638a41fadfd72357f2f3a4325e20b856c563365128f72feaa406f8c92d
fetch https://raw.githubusercontent.com/sqlite/sqlite/version-3.46.1/sqlite3.1 "$C/sqlite/sqlite3.1" 161127f79ba85a39c43520a33174d817a2465159ddf034aaddd4a696fe133564
fetch https://raw.githubusercontent.com/sqlite/sqlite/version-3.46.1/src/shell.c.in "$C/sqlite/shell.c.in" 99fdd543bec73920b95c838ecd3198d327f5f02c0d1bee75ffdbb6dc11c633b9
python3 - "$C/sqlite" <<'PY'
import sys, zipfile, os
d = sys.argv[1]
with zipfile.ZipFile(os.path.join(d, "sqlite-doc-3460100.zip")) as z:
    for n in ["cli.html", "lang_attach.html", "lang_vacuum.html", "lang_droptable.html", "lang_corefunc.html", "lang_select.html", "c3ref/open.html", "c3ref/set_authorizer.html", "c3ref/c_alter_table.html", "pragma.html", "copyright.html"]:
        z.extract("sqlite-doc-3460100/" + n, d)
PY
echo "evidence-cache ready"
