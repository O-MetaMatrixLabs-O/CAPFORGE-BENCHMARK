"""Every file validates, and records that would fabricate review or results are rejected by the schemas."""
import copy, json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "schemas" / "v0.2"


@pytest.fixture(scope="module")
def v():
    reg, schemas = Registry(), {}
    for p in S.glob("*.schema.json"):
        s = json.loads(p.read_text())
        Draft202012Validator.check_schema(s)
        reg = reg.with_resource(s["$id"], Resource.from_contents(s))
        schemas[p.stem.replace(".schema", "")] = s
    return lambda name: Draft202012Validator(schemas[name], registry=reg)


def first(path):
    return copy.deepcopy(json.loads((ROOT / path).read_text())["records"][0])


def ok(v, name, obj):
    return not list(v(name).iter_errors(obj))


def test_all_schemas_are_valid_draft_2020_12(v):
    assert len(list(S.glob("*.schema.json"))) == 14


def test_empty_reviewer_registry_validates(v):
    assert ok(v, "reviewer-registry", json.loads((ROOT / "reviews/reviewers.json").read_text()))


def test_reviewer_entry_requires_coi_and_attestation(v):
    reg = {"schema_version": "0.2", "reviewers": [{"reviewer_id": "REV-001", "roles": ["primary_labeler"],
           "appointed_on": "2027-01-01", "appointed_by": "x", "qualification_summary": "x"}]}
    assert not ok(v, "reviewer-registry", reg)


def test_completed_role_requires_reviewer_and_log(v):
    r = first("datasets/development/sqlite/permission-classifications.json")
    r["provenance"]["review"]["primary_labeler"] = {"status": "completed"}
    assert not ok(v, "permission-classification", r)


def test_reviewer_id_format_enforced(v):
    r = first("datasets/development/sqlite/permission-classifications.json")
    r["provenance"]["review"]["primary_labeler"] = {"status": "pending", "reviewer_id": "Dr. Someone"}
    assert not ok(v, "permission-classification", r)


def test_observation_cannot_be_a_vulnerability_claim(v):
    r = first("datasets/development/sqlite/observations.json")
    assert ok(v, "behavior-observation", r)
    r["not_a_vulnerability_claim"] = False
    assert not ok(v, "behavior-observation", r)


def test_execution_contexts_cannot_claim_tested(v):
    r = first("datasets/development/sqlite/execution-contexts.json")
    r["status"] = "tested"
    assert not ok(v, "execution-context", r)


def test_adversarial_cases_cannot_require_network(v):
    r = first("datasets/development/sqlite/adversarial-test-cases.json")
    assert ok(v, "adversarial-test-case", r)
    r["network_required"] = True
    assert not ok(v, "adversarial-test-case", r)
    r["network_required"], r["execution_status"] = False, "passed"
    assert not ok(v, "adversarial-test-case", r)


def test_evidence_must_be_independent_of_capforge(v):
    r = first("datasets/development/sqlite/permission-classifications.json")
    r["evidence"][0]["independent_of_capforge"] = False
    assert not ok(v, "permission-classification", r)


def test_evaluation_result_must_not_use_sut_outputs_as_truth(v):
    res = {"run_id": "RUN-X", "is_formal": False, "status": "draft", "benchmark": {"repo_commit": "0" * 40,
           "benchmark_version": "0.2", "datasets": []}, "system_under_test": {"name": "x", "repo": "x", "commit": "0" * 40,
           "config": {}, "config_sha256": "0" * 64}, "environment": {"os": "x", "kernel": "x", "arch": "x", "isolation": "x",
           "targets": []}, "evaluators": [], "metrics": [], "case_results": [], "operator": "x",
           "started_at": "2027-01-01T00:00:00Z", "finished_at": "2027-01-01T00:00:00Z",
           "output_tier": "evaluation_output", "reference_truth_policy": {"sut_outputs_used_as_reference": True}}
    assert not ok(v, "evaluation-result", res)
