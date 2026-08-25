#!/usr/bin/env python3
"""Validate every export in data/frozen/instance-evidence/ against the schema contract.

Deterministic, offline, stdlib-only: envelope shape, per-class key whitelist (fail-closed),
value regexes/types, and the filesystem-path sweep over every string. Any third party can
run it with zero knowledge of the private originals. Exit code == number of violations.

    python scripts/validate_instance_evidence.py [DIR]
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import instance_evidence_spec as spec  # noqa: E402


def main() -> int:
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else \
        ROOT / "data" / "frozen" / "instance-evidence"
    results = spec.validate_tree(directory)
    if not results:
        print(f"[note] no exports in {directory} yet — nothing to validate (0 violations)")
        return 0
    total = 0
    for path, errs in results.items():
        if errs:
            total += len(errs)
            print(f"[FAIL] {path}")
            for e in errs:
                print(f"   - {e}")
        else:
            print(f"[PASS] {path}")
    if total:
        print(f"[FAIL] {total} violation(s) across {len(results)} file(s)")
    else:
        print(f"[PASS] {len(results)} file(s), schema {spec.SCHEMA_VERSION}, 0 violations")
    return total


if __name__ == "__main__":
    raise SystemExit(main())
