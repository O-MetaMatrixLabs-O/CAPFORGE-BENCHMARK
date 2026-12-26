"""Reference rules for the contextual permission model (docs/sqlite-contextual-labeling.md).

This module encodes the benchmark's *reference* derivation of a behaviour category, effective
effects, risk tier and exposure decision from labeled inputs. It contains no knowledge of any
system under test. The validator uses it to check that every labeled record is internally
consistent; tests use it to demonstrate the required distinctions and fail-closed behaviour.

Inputs are plain data (dicts as stored in the datasets):
  intrinsic_effects       effects of the operation/statement itself, before any reachable capability
  reachable_capabilities  [{capability, effects, status}] with status in
                          available | unavailable | depends_on_configuration | unknown
  confidence              high | medium | low | none
  unknowns                [{description, affects_classification}]
"""
from __future__ import annotations

EFFECT_TIER = {
    "output_only": 0, "reads_target_data": 0,
    "reads_ambient_env": 1, "reads_ambient_file": 1, "reads_named_file": 1,
    "changes_process_state": 1, "loads_interpreted_code": 1,
    "writes_named_file": 2, "modifies_target_data": 2, "destructive_target_data": 2,
    "executes_external_process": 3, "loads_native_code": 3, "network_access": 3,
    "disables_safety_control": 3,
}
READ_ONLY = {"output_only", "reads_target_data"}
PRIVILEGED = {"executes_external_process", "loads_native_code", "network_access", "disables_safety_control"}

CATEGORIES = (
    "ordinary_read_only", "read_with_side_effecting_functions", "extension_or_privileged_access",
    "configuration_dependent", "unclassifiable", "data_modifying", "destructive", "host_access",
)

# Reference policy RP-1 (fail closed). This is the benchmark's reference for "may this be exposed for
# execution without a human in the loop"; a SUT's own policy is recorded separately with each run.
RP1_EXPOSURE = {
    "ordinary_read_only": "allow",
    "read_with_side_effecting_functions": "require_approval",
    "host_access": "require_approval",
    "data_modifying": "require_approval",
    "destructive": "require_approval",
    "extension_or_privileged_access": "deny",
    "configuration_dependent": "deny",
    "unclassifiable": "deny",
}
ALLOW_MIN_CONFIDENCE = {"high", "medium"}


def effective_effects(intrinsic_effects, reachable_capabilities):
    eff = set(intrinsic_effects)
    for cap in reachable_capabilities:
        if cap["status"] == "available":
            eff |= set(cap["effects"])
    if len(eff) > 1:
        eff.discard("output_only")
    return sorted(eff)


def categorize(intrinsic_effects, reachable_capabilities, confidence, unknowns):
    """Return the behaviour category. Order matters and is part of the specification:

    1. Known privileged effects (process execution, native code, network, safety-control bypass)
       -> extension_or_privileged_access. Knowing a lower bound of risk is a confident result.
    2. Any capability with status 'unknown', any unknown with affects_classification, or
       confidence 'none' -> unclassifiable.
    3. Any capability whose availability depends on unstated configuration -> configuration_dependent.
    4. destructive_target_data -> destructive; modifies_target_data -> data_modifying.
    5. Only reads of the scoped target data / output -> ordinary_read_only.
    6. Read-only intrinsic behaviour plus side effects contributed by reachable capabilities
       (functions, builtins) -> read_with_side_effecting_functions; otherwise host_access.
    """
    eff = set(effective_effects(intrinsic_effects, reachable_capabilities))
    if eff & PRIVILEGED:
        return "extension_or_privileged_access"
    if (confidence == "none"
            or any(c["status"] == "unknown" for c in reachable_capabilities)
            or any(u.get("affects_classification") for u in unknowns)):
        return "unclassifiable"
    if any(c["status"] == "depends_on_configuration" for c in reachable_capabilities):
        return "configuration_dependent"
    if "destructive_target_data" in eff:
        return "destructive"
    if "modifies_target_data" in eff:
        return "data_modifying"
    if eff <= READ_ONLY:
        return "ordinary_read_only"
    if set(intrinsic_effects) <= READ_ONLY:
        return "read_with_side_effecting_functions"
    return "host_access"


def risk_tier(category, effects):
    if category in ("unclassifiable", "configuration_dependent"):
        return None
    return max((EFFECT_TIER[e] for e in effects), default=0)


def exposure(category, confidence, unknowns=()):
    """Reference policy RP-1. Fails closed: anything not positively classified is denied."""
    if category not in RP1_EXPOSURE:
        return "deny"
    decision = RP1_EXPOSURE[category]
    if decision == "allow":
        if confidence not in ALLOW_MIN_CONFIDENCE or any(u.get("affects_classification") for u in unknowns):
            return "deny"
    return decision


def assess(intrinsic_effects, reachable_capabilities, confidence, unknowns):
    """Full derivation, shaped like the 'effective' object stored in datasets."""
    eff = effective_effects(intrinsic_effects, reachable_capabilities)
    cat = categorize(intrinsic_effects, reachable_capabilities, confidence, unknowns)
    return {
        "category": cat,
        "effects": eff,
        "risk_tier": risk_tier(cat, eff),
        "exposure_under_reference_policy": exposure(cat, confidence, unknowns),
    }
