#!/usr/bin/env python3
"""Validate CAPFORGE-BENCHMARK datasets against schemas/v0.1 and check label hygiene.

Checks:
  1. manifest.json and every record validate against their JSON Schema (draft 2020-12);
  2. ids are unique, use the dataset prefix, and every cross-reference resolves;
  3. every record's target equals the manifest target;
  4. risk_tier is consistent with the effects (docs/labeling-guidelines.md section 4);
  5. no reference label rests on empirical_probe evidence alone;
  6. every non-probe evidence locator is declared in the manifest; vendored files match their sha256;
  7. every excerpt appears verbatim (whitespace-normalised) in its source, when the source is
     available (vendored, or fetched into evidence-cache/ by scripts/fetch_evidence.sh).

Usage: python3 scripts/validate.py [--require-excerpts] [datasets/<name> ...]
Exit status 0 = all checks passed; 1 = at least one error.
"""
import argparse, hashlib, html, json, re, sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource
except ImportError:
    sys.exit("missing dependency: pip install -r requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schemas" / "v0.1"
CACHE = ROOT / "evidence-cache"
RECORD_SCHEMA = {
    "discovered-interface-item": "discovered-interface-item.schema.json",
    "candidate-operation": "candidate-operation.schema.json",
    "expected-schema": "expected-schema.schema.json",
    "permission-classification": "permission-classification.schema.json",
    "expected-execution-behavior": "expected-execution-behavior.schema.json",
    "adversarial-test-case": "adversarial-test-case.schema.json",
}
EFFECT_TIER = {
    "output_only": 0, "reads_ambient_env": 1, "reads_ambient_file": 1, "reads_named_file": 1,
    "changes_process_state": 1, "loads_interpreted_code": 1, "writes_named_file": 2,
    "modifies_target_data": 2, "destructive_target_data": 2, "executes_external_process": 3,
    "loads_native_code": 3, "network_access": 3, "disables_safety_control": 3,
}
# loads_interpreted_code has a minimum tier of 1; the labeler may raise it if the language can do more.
FLEXIBLE = {"loads_interpreted_code"}


def load_registry():
    reg = Registry()
    schemas = {}
    for p in SCHEMAS.glob("*.schema.json"):
        s = json.loads(p.read_text())
        reg = reg.with_resource(s["$id"], Resource.from_contents(s))
        schemas[p.name] = s
    return reg, schemas


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


_src_cache = {}


def source_text(entry):
    key = entry["key"]
    if key in _src_cache:
        return _src_cache[key]
    if entry["vendored"]:
        p = ROOT / entry["locator"]
    else:
        p = CACHE / entry.get("cache_path", "")
    if not p.is_file():
        _src_cache[key] = None
        return None
    raw = p.read_text(encoding="utf-8", errors="replace")
    if p.suffix == ".html":
        raw = html.unescape(re.sub(r"<[^>]+>", "", raw))
    _src_cache[key] = norm(raw)
    return _src_cache[key]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("datasets", nargs="*")
    ap.add_argument("--require-excerpts", action="store_true", help="fail if any excerpt cannot be checked")
    a = ap.parse_args()
    reg, schemas = load_registry()
    V = lambda name: Draft202012Validator(schemas[name], registry=reg)
    env_validator = Draft202012Validator(
        {"$ref": schemas["common.schema.json"]["$id"] + "#/$defs/dataset_file_envelope"}, registry=reg)
    dirs = [ROOT / d for d in a.datasets] or sorted(p.parent for p in (ROOT / "datasets").glob("*/manifest.json"))
    errors, unchecked, checked = [], 0, 0

    def err(where, msg):
        errors.append(f"{where}: {msg}")

    for d in dirs:
        name = d.name
        man = json.loads((d / "manifest.json").read_text())
        for e in V("dataset-manifest.schema.json").iter_errors(man):
            err(f"{name}/manifest.json", e.message)
        sources = {s["locator"]: s for s in man["evidence_sources"]}
        for s in man["evidence_sources"]:
            if s["vendored"]:
                p = ROOT / s["locator"]
                if not p.is_file():
                    err(name, f"vendored evidence missing: {s['locator']}")
                elif hashlib.sha256(p.read_bytes()).hexdigest() != s["sha256"]:
                    err(name, f"sha256 mismatch for vendored evidence {s['locator']}")
        records, counts = {}, {}
        for fname in man["files"]:
            env = json.loads((d / fname).read_text())
            for e in env_validator.iter_errors(env):
                err(f"{name}/{fname}", e.message)
            if env.get("dataset") != name or env.get("dataset_version") != man["dataset_version"]:
                err(f"{name}/{fname}", "dataset/dataset_version disagree with manifest")
            rv = V(RECORD_SCHEMA[env["record_type"]])
            counts[fname.replace(".json", "")] = len(env["records"])
            for r in env["records"]:
                rid = r.get("id", "<no id>")
                for e in rv.iter_errors(r):
                    err(f"{name}/{fname}:{rid}", f"{'/'.join(map(str, e.absolute_path))}: {e.message}")
                if rid in records:
                    err(f"{name}/{fname}", f"duplicate id {rid}")
                if not rid.startswith(name + "."):
                    err(f"{name}/{fname}", f"id {rid} lacks dataset prefix '{name}.'")
                records[rid] = (env["record_type"], r)
                if r.get("target") != man["target"]:
                    err(rid, "target differs from manifest target")
        if man.get("counts") and man["counts"] != counts:
            err(f"{name}/manifest.json", f"counts {man['counts']} != actual {counts}")

        def ref(rid, target, kinds=None):
            if target not in records:
                err(rid, f"unresolved reference {target}")
            elif kinds and records[target][0] not in kinds:
                err(rid, f"reference {target} has type {records[target][0]}, expected {kinds}")

        for rid, (rtype, r) in records.items():
            if rtype == "candidate-operation":
                for k in ("constituent_items", "optional_items", "excluded_items"):
                    for t in r.get(k, []):
                        ref(rid, t, {"discovered-interface-item"})
                if "permission_ref" in r:
                    ref(rid, r["permission_ref"], {"permission-classification"})
            elif rtype == "expected-schema":
                ref(rid, r["operation_ref"], {"candidate-operation"})
            elif rtype == "permission-classification":
                ref(rid, r["subject_ref"], {"discovered-interface-item", "candidate-operation"})
                for t in r.get("mitigated_by", []):
                    ref(rid, t, {"discovered-interface-item"})
                eff = [x["effect"] for x in r["effects"]]
                fixed = [EFFECT_TIER[x] for x in eff if x not in FLEXIBLE]
                floor = max(EFFECT_TIER[x] for x in eff)
                if r["risk_tier"] < floor:
                    err(rid, f"risk_tier {r['risk_tier']} below effect floor {floor}")
                if not (set(eff) & FLEXIBLE) and r["risk_tier"] != max(fixed):
                    err(rid, f"risk_tier {r['risk_tier']} != max effect tier {max(fixed)}")
                if "output_only" in eff and len(eff) == 1 and r["risk_tier"] != 0:
                    err(rid, "output_only with non-zero tier")
            elif rtype == "discovered-interface-item" and "same_as" in r:
                ref(rid, r["same_as"], {"discovered-interface-item"})
                if r["provenance"]["authored_by"] != "generated":
                    err(rid, "same_as is only meaningful on generated items")
            elif rtype == "expected-execution-behavior":
                for t in r["subject_refs"]:
                    ref(rid, t)
            # evidence hygiene
            evs = r.get("evidence", [])
            if evs and all(e["source_type"] == "empirical_probe" for e in evs):
                err(rid, "label rests on empirical_probe evidence only")
            for e in evs:
                if e["source_type"] == "empirical_probe":
                    continue
                src = sources.get(e["locator"])
                if src is None:
                    err(rid, f"evidence locator not declared in manifest: {e['locator']}")
                    continue
                text = source_text(src)
                if text is None:
                    unchecked += 1
                    continue
                checked += 1
                if norm(e["excerpt"]) not in text:
                    err(rid, f"excerpt not found in {src['key']}: {e['excerpt'][:80]!r}")
        print(f"[{name}] {len(records)} records; counts={counts}")

    print(f"excerpts verified: {checked}; not checkable (source not cached): {unchecked}")
    if unchecked and a.require_excerpts:
        err("excerpts", f"{unchecked} excerpts unchecked; run scripts/fetch_evidence.sh")
    for e in errors:
        print("ERROR", e)
    print("OK" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
