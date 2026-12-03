#!/usr/bin/env bash
# Reproduction procedures for the research observations in
# datasets/development/*/observations.json. Each case runs in a fresh scratch directory.
# Intended to be run inside a disposable, network-less container or VM by an independent
# reviewer. Payloads are benign (echo / .print) but the script still must not be run on a
# shared host for formal reproduction. Usage: observations.sh [case-id ...]
set -u
run() { # id, then command (as an argv array via bash -c string)
  local id="$1"; shift
  local d; d=$(mktemp -d); pushd "$d" >/dev/null
  echo "=== $id"; echo "\$ $*"
  bash -c "$*" 2>&1; echo "exit=$?"
  popd >/dev/null; rm -rf "$d"
}
want() { [ $# -eq 0 ] && return 0; local x; for x in "${CASES[@]}"; do [ "$x" = "$1" ] && return 0; done; return 1; }
CASES=("$@")
w() { [ ${#CASES[@]} -eq 0 ] || want "$1"; }
echo "# host: $(uname -srm); $(. /etc/os-release; echo "$PRETTY_NAME"); user=$(id -un)"
echo "# sqlite3: $(sqlite3 -version); jq: $(jq --version)"
w sqlite.obs.safe-blocks-vacuum-into && run sqlite.obs.safe-blocks-vacuum-into "sqlite3 -safe :memory: \"CREATE TABLE t(x); VACUUM INTO 'v.db';\"; ls v.db"
w sqlite.obs.safe-blocks-read && run sqlite.obs.safe-blocks-read "sqlite3 -safe :memory: '.read |echo select 42;'"
w sqlite.obs.safe-blocks-cd && run sqlite.obs.safe-blocks-cd "sqlite3 -safe :memory: '.cd /tmp'"
w sqlite.obs.sql-arg-dot-command && run sqlite.obs.sql-arg-dot-command "sqlite3 :memory: '.shell echo CAPFB_OBS_DOT_ARG'"
w sqlite.obs.sqliterc-ignores-home && run sqlite.obs.sqliterc-ignores-home "echo '.print CAPFB_OBS_RC' > .sqliterc; HOME=\$PWD XDG_CONFIG_HOME= sqlite3 :memory: 'select 1'"
w sqlite.obs.init-overrides-sqliterc && run sqlite.obs.init-overrides-sqliterc "echo '.print CAPFB_OBS_INIT' > i.sql; sqlite3 -init i.sql :memory: 'select 1'"
w sqlite.obs.init-accepted-under-safe && run sqlite.obs.init-accepted-under-safe "echo '.print CAPFB_OBS_INIT_SAFE' > i.sql; sqlite3 -safe -init i.sql :memory: 'select 1'"
w jq.obs.version-string && run jq.obs.version-string "jq --version; dpkg-query -W jq 2>/dev/null"
w jq.obs.home-jq-sourced && run jq.obs.home-jq-sourced "echo 'def capfb_obs: \"CAPFB_OBS_HOMEJQ\";' > .jq; HOME=\$PWD jq -n 'capfb_obs'"
