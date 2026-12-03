#!/usr/bin/env python3
"""Mechanically enumerate option / dot-command names from vendored help output.

Output: datasets/<tool>/help-universe.generated.json (record_type discovered-interface-item,
authored_by=generated, author_kind=script). These records are a COMPLETE list of what the
binary's own help text advertises; they carry no permission labels. Each is linked with
`same_as` to a manually curated item when one exists. Deterministic: same input -> same output.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
GEN = "scripts/extract_help_universe.py v0.1"

def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "x"

def jq_names(text):
    out = []
    for line in text.splitlines():
        m = re.match(r"^\s{2,}((?:-[A-Za-z], )?--?[A-Za-z][\w-]*|--)(?=\s|$)(.*)$", line)
        if not m: continue
        names = [n.strip() for n in m.group(1).split(",")]
        long = [n for n in names if n.startswith("--")] or names
        out.append((long[0], [n for n in names if n != long[0]], line.strip(), "cli_option"))
    return out

def sqlite_names(help_text, dot_text):
    out = []
    for line in help_text.splitlines():
        m = re.match(r"^\s{2,}(--|-\[?[A-Za-z][\w\[\]-]*)", line)
        if m: out.append((m.group(1), [], line.strip(), "cli_option"))
    for line in dot_text.splitlines():
        m = re.match(r"^(\.[a-z_]+)\b", line)
        if m: out.append((m.group(1), [], line.strip(), "dot_command"))
    return out

def build(ds, entries):
    """entries: list of (name, aliases, help_line, kind, evidence_source)"""
    curated = json.loads((ROOT / f"datasets/{ds}/interface-items.json").read_text())
    man = json.loads((ROOT / f"datasets/{ds}/manifest.json").read_text())
    index = {}
    for r in curated["records"]:
        for n in [r["name"]] + r["aliases"]:
            index[n] = r["id"]
    recs, seen = [], set()
    for name, aliases, line, kind, src in entries:
        sid = f"{ds}.item.gen-{slug(name)}"
        if sid in seen:
            continue
        seen.add(sid)
        r = {"id": sid, "target": man["target"], "kind": kind, "name": name, "aliases": aliases,
             "discoverability": {"in_help_output": True, "in_manual": False, "notes": "in_manual not assessed by the generator"},
             "in_scope_for_discovery": True,
             "evidence": [{"source_type": "official_help_output", "locator": src["locator"], "source_version": src["source_version"],
                           "excerpt": line, "independent_of_capforge": True}],
             "provenance": {"authored_by": "generated", "author_kind": "script", "label_status": "draft",
                            "labelers": [], "reviewers": ["TBD"], "generator": GEN}}
        cid = index.get(name) or next((index[a] for a in aliases if a in index), None)
        if cid:
            r["same_as"] = cid
        recs.append(r)
    env = {"record_type": "discovered-interface-item", "schema_version": "0.1", "dataset": ds,
           "dataset_version": man["dataset_version"], "records": recs}
    out = ROOT / f"datasets/{ds}/help-universe.generated.json"
    out.write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n")
    print(f"{ds}: {len(recs)} generated items, {sum(1 for r in recs if 'same_as' in r)} linked to curated items")


def sources(ds):
    return json.loads((ROOT / f"datasets/{ds}/manifest.json").read_text())["evidence_sources"]


if __name__ == "__main__":
    src = {s["key"]: s for s in sources("jq")}["jq-help"]
    build("jq", [(*e, src) for e in jq_names((ROOT / src["locator"]).read_text())])
    s = {x["key"]: x for x in sources("sqlite")}
    h, d = s["sqlite3-help"], s["sqlite3-dothelp"]
    entries = [(*e, h) for e in sqlite_names((ROOT / h["locator"]).read_text(), "")]
    entries += [(*e, d) for e in sqlite_names("", (ROOT / d["locator"]).read_text())]
    build("sqlite", entries)
