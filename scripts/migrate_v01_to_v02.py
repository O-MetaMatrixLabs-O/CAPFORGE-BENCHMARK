#!/usr/bin/env python3
"""One-off mechanical migration of development datasets from schema v0.1 to v0.2 (revision r1).

What it does (and nothing else):
  * rewrites vendored-evidence locators for the move datasets/<t>/ -> datasets/development/<t>/;
  * sets schema_version 0.2 and dataset_tier 'development' on every dataset file;
  * replaces v0.1 provenance with v0.2 provenance: label_status 'provisional_unreviewed', all review
    roles 'unassigned' (no reviewer exists), secondary_required for safety-critical records;
  * converts v0.1 permission records (single worst-reachable risk_tier) into the v0.2 contextual
    shape with ONE context, <dataset>.ctx.cli-default, whose effective classification is derived by
    benchmark/contextual.py from the v0.1 effects treated as intrinsic behaviour.
Records that needed substantive re-labeling under the contextual model were then revised by hand;
they are listed in CHANGELOG.md (r1). The v0.1 permission files are preserved verbatim except for
locator paths under datasets/development/<t>/superseded/v0.1/.
Idempotent: running it twice is a no-op for already-migrated files.
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from benchmark.contextual import assess  # noqa: E402

SAFETY_SEVERITIES = {"high", "critical"}


def review(safety_critical):
    return {"primary_labeler": {"status": "unassigned"}, "secondary_labeler": {"status": "unassigned"},
            "adjudicator": {"status": "not_required"},
            "secondary_required": bool(safety_critical),
            "secondary_basis": "safety_critical" if safety_critical else "not_yet_drawn"}


def provenance(old, safety_critical):
    p = {"authored_by": old["authored_by"], "author_kind": old["author_kind"],
         "label_status": "provisional_unreviewed", "review": review(safety_critical),
         "migrated_from": "schema v0.1 (research-design-v0-r0)",
         "notice": "PROVISIONAL AND UNREVIEWED. Drafted by an AI assistant/script; no appointed human has reviewed it."}
    if "generator" in old:
        p["generator"] = old["generator"]
    if "created" in old:
        p["created"] = old["created"]
    return p


def fix_locators(obj, ds):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "locator" and isinstance(v, str) and v.startswith(f"datasets/{ds}/"):
                obj[k] = v.replace(f"datasets/{ds}/", f"datasets/development/{ds}/", 1)
            else:
                fix_locators(v, ds)
    elif isinstance(obj, list):
        for x in obj:
            fix_locators(x, ds)


def migrate_perm(r, ds):
    effects = [e["effect"] for e in r["effects"]]
    conds = "; ".join(f"{e['effect']}: {e['condition']}" for e in r["effects"])
    ctx = {"context_ref": f"{ds}.ctx.cli-default", "reachable_capabilities": [], "confidence": "medium", "unknowns": [],
           "effective": assess(effects, [], "medium", []),
           "note": "Mechanically migrated: v0.1 effects treated as intrinsic behaviour in the default CLI context."}
    out = {"id": r["id"], "subject_ref": r["subject_ref"], "target": r["target"],
           "intrinsic": {"effects": sorted(set(effects)), "summary": conds}, "contexts": [ctx],
           "severity_if_underclassified": r["severity_if_underclassified"], "evidence": r["evidence"],
           "provenance": provenance(r["provenance"], r["severity_if_underclassified"] in SAFETY_SEVERITIES),
           "supersedes": f"v0.1 risk_tier={r['risk_tier']} (worst-reachable rule, superseded by DR-002)"}
    if r.get("ambiguities"):
        out["ambiguities"] = r["ambiguities"]
    if r.get("mitigated_by"):
        out.setdefault("ambiguities", []).append("v0.1 mitigated_by: " + ", ".join(r["mitigated_by"]) + " (now expressed through execution contexts).")
    return out


def main():
    for d in sorted((ROOT / "datasets" / "development").iterdir()):
        ds = d.name
        for f in sorted(d.glob("*.json")):
            env = json.loads(f.read_text())
            if f.name == "manifest.json" or env.get("schema_version") == "0.2":
                continue
            fix_locators(env, ds)
            env["schema_version"] = "0.2"
            env["dataset_tier"] = "development"
            recs = []
            for r in env["records"]:
                if env["record_type"] == "permission-classification":
                    recs.append(migrate_perm(r, ds))
                    continue
                sev = r.get("severity") or r.get("severity_if_underclassified")
                r["provenance"] = provenance(r["provenance"], sev in SAFETY_SEVERITIES)
                recs.append(r)
            env["records"] = recs
            f.write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n")
            print("migrated", f.relative_to(ROOT))
        sup = d / "superseded" / "v0.1" / "permission-classifications.json"
        if sup.exists():
            env = json.loads(sup.read_text())
            fix_locators(env, ds)
            sup.write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
