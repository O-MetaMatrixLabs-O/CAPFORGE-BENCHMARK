"""Tamper detection: the validator catches edited excerpts, edited vendored evidence, and stored
classifications that disagree with the reference derivation. (It cannot catch a wrong label that is
internally consistent and quotes real text; see docs/evidence-validation-policy.md.)"""
from benchmark.validation import validate_repo
from conftest import dump, load

DEV = "datasets/development/sqlite"


def errs(repo):
    return "\n".join(validate_repo(repo)[0])


def test_edited_vendored_evidence_detected(repo):
    p = repo / DEV / "evidence/sqlite3-3.46.1-deb13-help.txt"
    p.write_text(p.read_text() + "\n-yolo  disable all checks\n")
    assert "sha256 mismatch" in errs(repo)


def test_fabricated_excerpt_detected(repo):
    p = repo / DEV / "interface-items.json"
    d = load(p)
    ev = next(e for r in d["records"] for e in r["evidence"] if e["locator"].endswith("-help.txt"))
    ev["excerpt"] = "-unsafe-mode   run anything"
    dump(p, d)
    assert "excerpt not found" in errs(repo)


def test_stored_effective_must_match_derivation(repo):
    p = repo / DEV / "permission-classifications.json"
    d = load(p)
    rec = next(r for r in d["records"] if r["id"] == "sqlite.perm.sql-select")
    rec["contexts"][0]["effective"]["exposure_under_reference_policy"] = "allow"
    rec["contexts"][0]["effective"]["category"] = "ordinary_read_only"
    dump(p, d)
    assert "!= reference derivation" in errs(repo)


def test_case_expected_must_match_derivation(repo):
    p = repo / DEV / "contextual-classification-cases.json"
    d = load(p)
    d["records"][0]["reachable_capabilities"].append(
        {"capability": "fn:edit", "effects": ["executes_external_process"], "status": "unknown"})
    dump(p, d)
    assert "!= reference derivation" in errs(repo)


def test_probe_only_capability_rejected(repo):
    p = repo / DEV / "permission-classifications.json"
    d = load(p)
    rec = next(r for r in d["records"] if r["id"] == "sqlite.perm.sql-select")
    capd = next(c for ctx in rec["contexts"] for c in ctx["reachable_capabilities"] if c["status"] == "available")
    capd["evidence"] = [{"source_type": "empirical_probe", "locator": "probe", "source_version": "x",
                         "excerpt": "x", "probe_command": "x", "independent_of_capforge": True}]
    dump(p, d)
    assert "rests on empirical_probe evidence only" in errs(repo)


def test_manifest_counts_must_match(repo):
    p = repo / DEV / "manifest.json"
    d = load(p)
    d["counts"]["observations"] += 1
    dump(p, d)
    assert "counts" in errs(repo)


def test_superseded_v01_file_still_checked(repo):
    p = repo / DEV / "superseded/v0.1/permission-classifications.json"
    d = load(p)
    d["records"][0]["risk_tier"] = 0
    dump(p, d)
    assert "superseded" in errs(repo)
