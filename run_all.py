#!/usr/bin/env python3
"""One-command replication.

Track 1 (light: stdlib + matplotlib): verify the provenance chain, run the harness KATs
and the reproducibility guard, validate the instance-evidence exports, regenerate the
figures into output/figures-replicated/ (NEVER over the sealed ones), then verify the
chain AGAIN — any script that accidentally wrote into a sealed directory fails loudly in
THIS run, not silently in the next verify. Track 2 (--with-rederive, heavy deps): re-run
the analyzers from the frozen corpora into output/rederived/ and compare against the
sealed scores (allclose; onnxruntime version noise documented in REPRODUCIBILITY.md).

Generation is NOT on this path (two-seals discipline): code/generate_corpus.py and the
private-instance sanitizer run operator-side, before sealing.

    python run_all.py
    python run_all.py --with-rederive
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RTOL = 1e-4  # cross-version onnxruntime noise; hash-instrument numbers reproduce exactly


def run(rel: str, *args: str) -> None:
    print(f"\n=== {rel} {' '.join(args)}".rstrip())
    subprocess.run([sys.executable, str(ROOT / rel), *args], check=True, cwd=ROOT)


def close(a, b, where: str) -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return [f"{where}: keys differ {sorted(set(a) ^ set(b))}"]
        out = []
        for k in a:
            out += close(a[k], b[k], f"{where}.{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{where}: length {len(a)} != {len(b)}"]
        out = []
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            out += close(x, y, f"{where}[{i}]")
        return out
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) \
            and not isinstance(a, bool) and not isinstance(b, bool):
        if not math.isclose(a, b, rel_tol=RTOL, abs_tol=1e-9):
            return [f"{where}: {a} !~ {b} (rtol={RTOL})"]
        return []
    return [] if a == b else [f"{where}: {a!r} != {b!r}"]


IGNORE_KEYS = {"created_utc"}  # timestamps differ between seal and rederive by design


def strip_volatile(obj):
    if isinstance(obj, dict):
        return {k: strip_volatile(v) for k, v in obj.items() if k not in IGNORE_KEYS}
    if isinstance(obj, list):
        return [strip_volatile(v) for v in obj]
    return obj


def compare_rederived() -> None:
    print("\n=== compare output/rederived/ vs sealed output/")
    problems = []
    for name in ("noise_floor.json", "e1_null.json", "e4_ablation.json", "paper_numbers.json"):
        sealed = strip_volatile(json.loads((ROOT / "output" / name).read_text(encoding="utf-8")))
        redone = strip_volatile(json.loads((ROOT / "output" / "rederived" / name)
                                           .read_text(encoding="utf-8")))
        errs = close(sealed, redone, name)
        print(f"  {name}: {'OK' if not errs else f'{len(errs)} mismatch(es)'}")
        problems += errs
    if problems:
        for p in problems[:20]:
            print(f"  [mismatch] {p}")
        raise SystemExit(f"[FAIL] rederive drifted from sealed scores: {len(problems)} mismatch(es)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Replicate from the frozen artifacts.")
    ap.add_argument("--with-rederive", action="store_true",
                    help="re-run the analyzers from the frozen corpora (heavy deps) and "
                         "compare against the sealed scores")
    args = ap.parse_args()

    run("scripts/verify_chain.py")            # integrity before touching anything
    run("tests/test_harness.py")
    run("tests/test_paper_numbers.py")
    run("scripts/validate_instance_evidence.py")
    run("scripts/make_figures.py")            # default mode: output/figures-replicated/
    if args.with_rederive:
        run("code/analyze_noise_floor.py", "--rederive")
        run("code/analyze_e1_null.py", "--rederive")
        run("code/analyze_e4_ablation.py", "--rederive")
        run("code/consolidate_numbers.py", "--rederive")
        compare_rederived()
    run("scripts/verify_chain.py")            # integrity AFTER: nothing sealed was touched

    print("\nAll replication steps passed (chain verified before AND after).")


if __name__ == "__main__":
    main()
