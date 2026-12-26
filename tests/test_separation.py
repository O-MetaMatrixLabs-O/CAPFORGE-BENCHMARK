"""Dataset tiers stay separate (docs/decisions/DR-005): development, reviewed reference, hidden holdout,
evaluation outputs. Each test mutates a disposable copy of the repository and expects the validator to object."""
import shutil

from benchmark.validation import validate_repo
from conftest import dump, load

DEV = "datasets/development/sqlite"


def errs(repo):
    return "\n".join(validate_repo(repo)[0])


def test_clean_copy_passes(repo):
    assert validate_repo(repo)[0] == []


def test_provisional_data_cannot_be_promoted_to_reference(repo):
    (repo / "datasets/reference").mkdir(exist_ok=True)
    shutil.copytree(repo / DEV, repo / "datasets/reference/sqlite")
    e = errs(repo)
    assert "does not match directory tier" in e
    assert "may hold only approved or frozen records" in e


def test_holdout_directory_rejects_case_data(repo):
    (repo / "datasets/holdout/cases.json").write_text("{}")
    assert "holdout case data must never be stored" in errs(repo)


def test_unknown_dataset_tier_directory_rejected(repo):
    (repo / "datasets/misc").mkdir()
    assert "unexpected directory misc/" in errs(repo)


def test_fabricated_reviewer_rejected(repo):
    p = repo / DEV / "permission-classifications.json"
    d = load(p)
    d["records"][0]["provenance"]["review"]["primary_labeler"] = {"status": "pending", "reviewer_id": "REV-001"}
    dump(p, d)
    assert "REV-001 is not in reviews/reviewers.json" in errs(repo)


def test_ai_label_cannot_claim_review_progress(repo):
    p = repo / DEV / "permission-classifications.json"
    d = load(p)
    d["records"][0]["provenance"]["label_status"] = "approved"
    dump(p, d)
    e = errs(repo)
    assert "claims review progress" in e and "without completed primary labeling" in e


def test_observation_cannot_claim_independent_reproduction(repo):
    p = repo / DEV / "observations.json"
    d = load(p)
    d["records"][0]["verification_status"] = "independently_reproduced"
    dump(p, d)
    assert "independently_reproduced without independent_reproductions" in errs(repo)


def test_capforge_cannot_be_a_source_of_truth(repo):
    p = repo / DEV / "permission-classifications.json"
    d = load(p)
    d["records"][0]["evidence"][0]["locator"] = "https://github.com/O-MetaMatrixLabs-O/CAPFORGE/blob/main/adapters/sqlite3/catalog.json"
    dump(p, d)
    assert "CAPFORGE" in errs(repo)


def test_results_directory_accepts_only_evaluation_results(repo):
    (repo / "results").mkdir(exist_ok=True)
    (repo / "results/run.json").write_text('{"labels": []}')
    assert "results/run.json" in errs(repo)
