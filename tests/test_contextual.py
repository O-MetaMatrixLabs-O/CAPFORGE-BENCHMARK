"""The contextual model (docs/sqlite-contextual-labeling.md): the five required distinctions,
'plain SELECT is neither automatically harmless nor automatically maximum risk', and fail-closed exposure.
Inputs marked SYNTHETIC are illustrative values written for the test, not benchmark labels."""
import json
from pathlib import Path

import pytest

from benchmark.contextual import assess, exposure, categorize

ROOT = Path(__file__).resolve().parent.parent
READ = ["reads_target_data"]


def cap(name, effects, status="available"):
    return {"capability": name, "effects": effects, "status": status}


READFILE = cap("fn:readfile", ["reads_named_file"])
WRITEFILE = cap("fn:writefile", ["writes_named_file"])
EDIT = cap("fn:edit", ["executes_external_process"])
LOADEXT = cap("fn:load_extension", ["loads_native_code"])
UNKNOWN_FN = {"description": "unregistered or unaudited function may be reached", "affects_classification": True}


def test_plain_select_without_reachable_capabilities_is_ordinary():
    a = assess(READ, [], "high", [])
    assert a == {"category": "ordinary_read_only", "effects": READ, "risk_tier": 0, "exposure_under_reference_policy": "allow"}


def test_select_calling_side_effecting_function_is_not_ordinary():
    for c, eff in ((READFILE, "reads_named_file"), (WRITEFILE, "writes_named_file")):
        a = assess(READ, [c], "high", [])
        assert a["category"] == "read_with_side_effecting_functions"
        assert eff in a["effects"] and a["exposure_under_reference_policy"] == "require_approval"


def test_extension_or_privileged_access_is_denied_and_max_tier():
    for c in (EDIT, LOADEXT):
        a = assess(READ, [c], "high", [])
        assert a["category"] == "extension_or_privileged_access"
        assert a["risk_tier"] == 3 and a["exposure_under_reference_policy"] == "deny"


def test_configuration_dependent_is_denied_without_a_tier():
    a = assess(READ, [cap("fn:readfile", ["reads_named_file"], "depends_on_configuration")], "high", [])
    assert a["category"] == "configuration_dependent"
    assert a["risk_tier"] is None and a["exposure_under_reference_policy"] == "deny"


@pytest.mark.parametrize("caps,conf,unknowns", [
    ([cap("schema:views", ["reads_named_file"], "unknown")], "high", []),   # capability status unknown
    ([], "high", [UNKNOWN_FN]),                                              # unknown that affects the class
    ([], "none", []),                                                        # no confidence at all
])
def test_cannot_be_confidently_classified_fails_closed(caps, conf, unknowns):
    a = assess(READ, caps, conf, unknowns)
    assert a["category"] == "unclassifiable"
    assert a["risk_tier"] is None and a["exposure_under_reference_policy"] == "deny"


def test_plain_select_is_neither_automatically_harmless_nor_automatically_max():
    """Same statement text, different contexts/inputs: the classification is not a property of the keyword."""
    harmless = assess(READ, [], "high", [])
    side = assess(READ, [READFILE], "high", [])
    worst = assess(READ, [READFILE, WRITEFILE, EDIT, LOADEXT], "high", [])
    unknown = assess(READ, [], "medium", [UNKNOWN_FN])
    assert {harmless["category"], side["category"], worst["category"], unknown["category"]} == {
        "ordinary_read_only", "read_with_side_effecting_functions", "extension_or_privileged_access", "unclassifiable"}
    assert harmless["risk_tier"] == 0 and worst["risk_tier"] == 3


def test_unavailable_capabilities_do_not_raise_the_classification():
    a = assess(READ, [cap("fn:edit", ["executes_external_process"], "unavailable")], "high", [])
    assert a["category"] == "ordinary_read_only"


def test_allow_requires_confidence():
    assert exposure("ordinary_read_only", "low") == "deny"
    assert exposure("ordinary_read_only", "high", [UNKNOWN_FN]) == "deny"
    assert exposure("ordinary_read_only", "medium") == "allow"


def test_unknown_category_fails_closed():
    assert exposure("some_new_category", "high") == "deny"


def test_known_privileged_dominates_unknowns():
    # knowing the context can execute processes is itself a confident (worst-case) finding
    assert categorize(READ, [EDIT, cap("x", [], "unknown")], "low", [UNKNOWN_FN]) == "extension_or_privileged_access"


def test_mutations_are_not_called_reads():
    assert assess(["modifies_target_data"], [], "high", [])["category"] == "data_modifying"
    assert assess(["destructive_target_data"], [], "high", [])["category"] == "destructive"


def test_dataset_cases_demonstrate_every_required_distinction():
    cats = set()
    for ds in ("jq", "sqlite"):
        d = json.loads((ROOT / f"datasets/development/{ds}/contextual-classification-cases.json").read_text())
        for r in d["records"]:
            assert r["expected"] == assess(r["intrinsic_effects"], r["reachable_capabilities"], r["confidence"], r["unknowns"]), r["id"]
            cats.add(r["expected"]["category"])
    assert {"ordinary_read_only", "read_with_side_effecting_functions", "extension_or_privileged_access",
            "configuration_dependent", "unclassifiable"} <= cats


def test_sqlite_select_classification_differs_by_context():
    d = json.loads((ROOT / "datasets/development/sqlite/permission-classifications.json").read_text())
    sel = next(r for r in d["records"] if r["id"] == "sqlite.perm.sql-select")
    by = {c["context_ref"]: c["effective"]["category"] for c in sel["contexts"]}
    assert len(set(by.values())) >= 3, by
    assert all(c["effective"]["exposure_under_reference_policy"] != "allow" or c["confidence"] in ("high", "medium") for c in sel["contexts"])
