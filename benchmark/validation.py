"""Repository validator for CAPFORGE-BENCHMARK (schemas v0.2; superseded v0.1 files are checked against v0.1).

What it checks (see docs/evidence-validation-policy.md for what these checks do NOT establish):
  schema      every manifest, envelope and record validates against its JSON Schema (draft 2020-12);
  identity    ids are unique, carry the dataset prefix, and cross-references resolve to the right type;
  target      every record's target equals the manifest target;
  contextual  every stored 'effective'/'expected' equals benchmark.contextual.assess() on the stored inputs;
  evidence    no label rests on empirical_probe evidence alone; every non-probe locator is declared in the
              manifest; vendored files match their sha256; every excerpt appears verbatim
              (whitespace-normalised) in its source when that source is available;
  review      every reviewer_id resolves to reviews/reviewers.json; a record drafted by an AI assistant or a
              script stays 'provisional_unreviewed' unless its primary labeling is completed; observations
              cannot claim independent reproduction without registered reviewers;
  separation  datasets/<tier>/ holds only manifests of that tier; datasets/reference/ holds only approved or
              frozen records reviewed by registered reviewers; datasets/holdout/ holds no case data;
              results/ holds only evaluation-result files; no evidence or record points at CAPFORGE.
"""
from __future__ import annotations

import hashlib, html, json, re
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from benchmark.contextual import assess

V01_TIER = {
    "output_only": 0, "reads_ambient_env": 1, "reads_ambient_file": 1, "reads_named_file": 1,
    "changes_process_state": 1, "loads_interpreted_code": 1, "writes_named_file": 2,
    "modifies_target_data": 2, "destructive_target_data": 2, "executes_external_process": 3,
    "loads_native_code": 3, "network_access": 3, "disables_safety_control": 3,
}
RECORD_SCHEMA = {t: f"{t}.schema.json" for t in (
    "discovered-interface-item", "candidate-operation", "expected-schema", "permission-classification",
    "expected-execution-behavior", "adversarial-test-case", "execution-context",
    "contextual-classification-case", "behavior-observation")}
TIERS = ("development", "reference", "holdout")
REVIEWED = {"approved", "frozen"}
# Locators/strings that would make CAPFORGE (the system under test) a source of benchmark truth.
CAPFORGE_RX = re.compile(r"O-MetaMatrixLabs-O/CAPFORGE(?!-BENCHMARK)|capforge/adapters|\bcapforge\.(?:adapters|catalog)\b", re.I)


def _norm(s):
    return re.sub(r"\s+", " ", s).strip()


class Repo:
    def __init__(self, root):
        self.root = Path(root)
        self.cache = self.root / "evidence-cache"
        self.errors, self.stats = [], {"excerpts_verified": 0, "excerpts_unchecked": 0, "records": 0,
                                       "contexts_recomputed": 0, "cases_recomputed": 0, "datasets": []}
        self.validators = {v: self._load(v) for v in ("v0.1", "v0.2")}
        self._src = {}

    def _load(self, version):
        reg, schemas = Registry(), {}
        for p in (self.root / "schemas" / version).glob("*.schema.json"):
            s = json.loads(p.read_text())
            reg = reg.with_resource(s["$id"], Resource.from_contents(s))
            schemas[p.name] = s
        mk = lambda s: Draft202012Validator(s, registry=reg)
        out = {n: mk(s) for n, s in schemas.items()}
        out["envelope"] = mk({"$ref": schemas["common.schema.json"]["$id"] + "#/$defs/dataset_file_envelope"})
        return out

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def schema(self, version, name, obj, where):
        for e in self.validators[version][name].iter_errors(obj):
            self.err(where, f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}")

    # ---------------------------------------------------------------- evidence
    def source_text(self, s):
        if s["key"] not in self._src:
            p = self.root / s["locator"] if s["vendored"] else self.cache / s.get("cache_path", "\0")
            if not p.is_file():
                self._src[s["key"]] = None
            else:
                raw = p.read_text(encoding="utf-8", errors="replace")
                if p.suffix == ".html":
                    raw = html.unescape(re.sub(r"<[^>]+>", "", raw))
                self._src[s["key"]] = _norm(raw)
        return self._src[s["key"]]

    def check_evidence(self, rid, evs, sources):
        for e in evs:
            if CAPFORGE_RX.search(e["locator"]):
                self.err(rid, f"evidence points at CAPFORGE: {e['locator']}")
            if e["locator"].startswith("results/"):
                self.err(rid, f"evidence cites an evaluation output: {e['locator']}")
            if e["source_type"] == "empirical_probe":
                continue
            src = sources.get(e["locator"])
            if src is None:
                self.err(rid, f"evidence locator not declared in manifest: {e['locator']}")
                continue
            text = self.source_text(src)
            if text is None:
                self.stats["excerpts_unchecked"] += 1
            elif _norm(e["excerpt"]) in text:
                self.stats["excerpts_verified"] += 1
            else:
                self.err(rid, f"excerpt not found in {src['key']}: {e['excerpt'][:80]!r}")

    @staticmethod
    def all_evidence(obj):
        """Every evidence object anywhere in a record (top level, capabilities, expectations, contexts)."""
        if isinstance(obj, dict):
            if "source_type" in obj and "excerpt" in obj:
                yield obj
            else:
                for v in obj.values():
                    yield from Repo.all_evidence(v)
        elif isinstance(obj, list):
            for v in obj:
                yield from Repo.all_evidence(v)

    # ---------------------------------------------------------------- reviewers
    def load_reviewers(self):
        p = self.root / "reviews" / "reviewers.json"
        if not p.is_file():
            self.err("reviews/reviewers.json", "missing")
            return {}
        reg = json.loads(p.read_text())
        self.schema("v0.2", "reviewer-registry.schema.json", reg, "reviews/reviewers.json")
        self.stats["reviewers_registered"] = len(reg.get("reviewers", []))
        return {r["reviewer_id"]: r for r in reg.get("reviewers", [])}

    def check_review(self, rid, prov, tier):
        review = prov.get("review", {})
        for role in ("primary_labeler", "secondary_labeler", "adjudicator"):
            a = review.get(role, {})
            if "reviewer_id" in a and a["reviewer_id"] not in self.reviewers:
                self.err(rid, f"{role} {a['reviewer_id']} is not in reviews/reviewers.json")
            if "reviewer_id" in a and a["reviewer_id"] in self.reviewers and \
                    role.replace("_labeler", "") not in " ".join(self.reviewers[a["reviewer_id"]]["roles"]):
                self.err(rid, f"{a['reviewer_id']} is not registered for role {role}")
        primary_done = review.get("primary_labeler", {}).get("status") == "completed"
        if prov.get("author_kind") in ("ai_assistant", "script") and not primary_done \
                and prov.get("label_status") != "provisional_unreviewed":
            self.err(rid, f"label_status {prov.get('label_status')!r} claims review progress but no primary labeling is recorded")
        if review.get("secondary_required") and prov.get("label_status") in REVIEWED \
                and review.get("secondary_labeler", {}).get("status") != "completed":
            self.err(rid, "approved/frozen safety-critical record without completed secondary labeling")
        if prov.get("label_status") in REVIEWED and not primary_done:
            self.err(rid, "approved/frozen record without completed primary labeling")
        if tier == "reference" and prov.get("label_status") not in REVIEWED:
            self.err(rid, f"datasets/reference/ may hold only approved or frozen records (found {prov.get('label_status')!r})")
        if prov.get("label_status") == "disputed" and not review.get("disagreement_refs"):
            self.err(rid, "disputed record without disagreement_refs")

    # ---------------------------------------------------------------- datasets
    def check_dataset(self, d, tier):
        name = d.name
        man = json.loads((d / "manifest.json").read_text())
        self.schema("v0.2", "dataset-manifest.schema.json", man, f"{tier}/{name}/manifest.json")
        if man.get("dataset_tier") != tier:
            self.err(f"{tier}/{name}", f"manifest dataset_tier {man.get('dataset_tier')!r} does not match directory tier {tier!r}")
        if tier == "reference" and not man.get("frozen"):
            self.err(f"{tier}/{name}", "reference datasets must be frozen")
        sources = {s["locator"]: s for s in man.get("evidence_sources", [])}
        for s in man.get("evidence_sources", []):
            if CAPFORGE_RX.search(s["locator"]):
                self.err(name, f"evidence source points at CAPFORGE: {s['locator']}")
            if s["vendored"]:
                p = self.root / s["locator"]
                if not p.is_file():
                    self.err(name, f"vendored evidence missing: {s['locator']}")
                elif hashlib.sha256(p.read_bytes()).hexdigest() != s["sha256"]:
                    self.err(name, f"sha256 mismatch for vendored evidence {s['locator']}")
        records, counts = {}, {}
        for fname in man.get("files", []):
            where = f"{tier}/{name}/{fname}"
            raw = (d / fname).read_text()
            if CAPFORGE_RX.search(raw):
                self.err(where, "file references CAPFORGE code or outputs")
            env = json.loads(raw)
            self.schema("v0.2", "envelope", env, where)
            if env.get("dataset") != name or env.get("dataset_version") != man["dataset_version"] \
                    or env.get("dataset_tier") != tier:
                self.err(where, "dataset/dataset_version/dataset_tier disagree with manifest")
            counts[fname.replace(".json", "")] = len(env["records"])
            for r in env["records"]:
                rid = r.get("id", "<no id>")
                self.schema("v0.2", RECORD_SCHEMA[env["record_type"]], r, f"{where}:{rid}")
                if rid in records:
                    self.err(where, f"duplicate id {rid}")
                if not rid.startswith(name + "."):
                    self.err(where, f"id {rid} lacks dataset prefix '{name}.'")
                records[rid] = (env["record_type"], r)
                if r.get("target") != man["target"]:
                    self.err(rid, "target differs from manifest target")
        if man.get("counts") and man["counts"] != counts:
            self.err(f"{name}/manifest.json", f"counts {man['counts']} != actual {counts}")
        self.stats["records"] += len(records)
        self.stats["datasets"].append(f"{tier}/{name}: {len(records)} records")
        self.check_records(records, sources, tier)
        for sf in man.get("superseded_files", []):
            self.check_superseded(d / sf["path"], name, sources)

    def check_records(self, records, sources, tier):
        def ref(rid, t, kinds=None):
            if t not in records:
                self.err(rid, f"unresolved reference {t}")
            elif kinds and records[t][0] not in kinds:
                self.err(rid, f"reference {t} has type {records[t][0]}, expected {sorted(kinds)}")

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
                seen = set()
                for i, c in enumerate(r["contexts"]):
                    ref(rid, c["context_ref"], {"execution-context"})
                    if c["context_ref"] in seen:
                        self.err(rid, f"context {c['context_ref']} listed twice")
                    seen.add(c["context_ref"])
                    want = assess(r["intrinsic"]["effects"], c["reachable_capabilities"], c["confidence"], c["unknowns"])
                    if c["effective"] != want:
                        self.err(rid, f"contexts[{i}] ({c['context_ref']}) effective {c['effective']} != reference derivation {want}")
                    self.stats["contexts_recomputed"] += 1
            elif rtype == "contextual-classification-case":
                ref(rid, r["subject_ref"], {"discovered-interface-item", "candidate-operation"})
                ref(rid, r["context_ref"], {"execution-context"})
                want = assess(r["intrinsic_effects"], r["reachable_capabilities"], r["confidence"], r["unknowns"])
                if r["expected"] != want:
                    self.err(rid, f"expected {r['expected']} != reference derivation {want}")
                if want["category"] not in r["demonstrates"]:
                    self.err(rid, f"demonstrates {r['demonstrates']} but derives {want['category']}")
                self.stats["cases_recomputed"] += 1
            elif rtype == "discovered-interface-item" and "same_as" in r:
                ref(rid, r["same_as"], {"discovered-interface-item"})
                if r["provenance"]["authored_by"] != "generated":
                    self.err(rid, "same_as is only meaningful on generated items")
            elif rtype == "expected-execution-behavior":
                for t in r["subject_refs"]:
                    ref(rid, t)
            elif rtype == "behavior-observation":
                for t in r.get("affects_records", []):
                    ref(rid, t)
                reps = r.get("independent_reproductions", [])
                for rep in reps:
                    if rep["reviewer_id"] not in self.reviewers:
                        self.err(rid, f"independent reproduction by unregistered reviewer {rep['reviewer_id']}")
                if r["verification_status"] == "independently_reproduced" and not reps:
                    self.err(rid, "verification_status independently_reproduced without independent_reproductions")
            evs = r.get("evidence", [])
            if evs and all(e["source_type"] == "empirical_probe" for e in evs):
                self.err(rid, "label rests on empirical_probe evidence only")
            for cap in (c for ctx in r.get("contexts", []) for c in ctx["reachable_capabilities"]) if rtype == "permission-classification" else r.get("reachable_capabilities", []):
                ce = cap.get("evidence", [])
                if cap["status"] in ("available", "unavailable") and ce and all(e["source_type"] == "empirical_probe" for e in ce):
                    self.err(rid, f"capability {cap['capability']} status {cap['status']} rests on empirical_probe evidence only")
            self.check_evidence(rid, list(self.all_evidence(r)), sources)
            self.check_review(rid, r.get("provenance", {}), tier)

    def check_superseded(self, path, name, sources):
        where = f"superseded {name}/{path.name}"
        if not path.is_file():
            self.err(where, "listed in manifest but missing")
            return
        env = json.loads(path.read_text())
        self.schema("v0.1", "envelope", env, where)
        if env.get("schema_version") != "0.1":
            self.err(where, "superseded files are kept at schema_version 0.1")
        for r in env["records"]:
            rid = f"{r.get('id')} (superseded)"
            self.schema("v0.1", RECORD_SCHEMA[env["record_type"]], r, rid)
            if env["record_type"] == "permission-classification":
                eff = [x["effect"] for x in r["effects"]]
                if r["risk_tier"] < max(V01_TIER[x] for x in eff):
                    self.err(rid, "v0.1 risk_tier below effect floor")
            self.check_evidence(rid, r.get("evidence", []), sources)
        self.stats["superseded_records"] = self.stats.get("superseded_records", 0) + len(env["records"])

    # ---------------------------------------------------------------- separation
    def check_layout(self):
        ds_root = self.root / "datasets"
        for p in ds_root.iterdir():
            if p.is_dir() and p.name not in TIERS:
                self.err("datasets", f"unexpected directory {p.name}/ (allowed: {', '.join(TIERS)})")
        hold = ds_root / "holdout"
        for p in hold.rglob("*") if hold.is_dir() else []:
            if p.is_file() and p.name not in ("README.md", ".gitignore"):
                self.err("datasets/holdout", f"{p.relative_to(self.root)}: holdout case data must never be stored in this repository")
        res = self.root / "results"
        for p in res.rglob("*.json") if res.is_dir() else []:
            obj = json.loads(p.read_text())
            self.schema("v0.2", "evaluation-result.schema.json", obj, str(p.relative_to(self.root)))
        for tier in ("development", "reference"):
            tdir = ds_root / tier
            for p in sorted(tdir.glob("*/manifest.json")) if tdir.is_dir() else []:
                self.check_dataset(p.parent, tier)

    def run(self, require_excerpts=False):
        self.reviewers = self.load_reviewers()
        self.check_layout()
        if require_excerpts and self.stats["excerpts_unchecked"]:
            self.err("excerpts", f"{self.stats['excerpts_unchecked']} excerpts unchecked; run scripts/fetch_evidence.sh")
        return self.errors, self.stats


def validate_repo(root, require_excerpts=False):
    return Repo(root).run(require_excerpts)
