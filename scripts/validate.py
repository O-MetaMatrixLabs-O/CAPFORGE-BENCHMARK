#!/usr/bin/env python3
"""Validate the CAPFORGE-BENCHMARK repository. Checks are listed in benchmark/validation.py;
what they do not establish is in docs/evidence-validation-policy.md.

Usage: python3 scripts/validate.py [--require-excerpts]
Exit status 0 = all checks passed; 1 = at least one error.
"""
import argparse, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    from benchmark.validation import validate_repo
except ImportError as e:
    sys.exit(f"missing dependency ({e}): pip install -r requirements.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--require-excerpts", action="store_true", help="fail if any excerpt cannot be checked")
    a = ap.parse_args()
    errors, st = validate_repo(ROOT, a.require_excerpts)
    for d in st["datasets"]:
        print(f"[{d}]")
    print(f"records: {st['records']} current + {st.get('superseded_records', 0)} superseded (v0.1); "
          f"registered reviewers: {st.get('reviewers_registered', 0)}")
    print(f"contextual derivations recomputed: {st['contexts_recomputed']} contexts, {st['cases_recomputed']} cases")
    print(f"excerpts verified verbatim: {st['excerpts_verified']}; not checkable (source not cached): {st['excerpts_unchecked']}")
    print("Note: excerpt matching shows a quote exists in its pinned source; it does not show the label is correct "
          "(docs/evidence-validation-policy.md).")
    for e in errors:
        print("ERROR", e)
    print("OK" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
