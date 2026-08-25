#!/usr/bin/env python3
"""Consolidate the headline numbers into output/paper_numbers.json — the single file the
paper's prose is tied to (the lab-side quality gate asserts prose == this JSON; the repo
test asserts this JSON == the per-analysis JSONs it was consolidated from).

    python code/consolidate_numbers.py [--rederive]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from corpus_io import ROOT, out_path, write_json  # noqa: E402

SCHEMA_VERSION = "1.0"


def load(name: str, rederive: bool) -> dict:
    path = (ROOT / "output" / "rederived" / name) if rederive else (ROOT / "output" / name)
    if not path.exists():
        raise SystemExit(f"[missing] {path} — run the analyzers first")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rederive", action="store_true")
    args = ap.parse_args()

    nf = load("noise_floor.json", args.rederive)
    e1 = load("e1_null.json", args.rederive)
    e4 = load("e4_ablation.json", args.rederive)

    sigma = {i["fingerprint"]: i["sigma_cos_ruido"] for i in nf["instruments"]}
    sigma_by_key = {f"{i['embedder']}:{i['dim']}": i["sigma_cos_ruido"]
                    for i in nf["instruments"]}
    headline = {
        "schema_version": SCHEMA_VERSION,
        "sources": {"noise_floor": "output/noise_floor.json",
                    "e1_null": "output/e1_null.json",
                    "e4_ablation": "output/e4_ablation.json"},
        "noise_floor_sigma_by_instrument": sigma_by_key,
        "noise_floor_sigma_by_fingerprint": sigma,
        "signals": nf["signals"],
        "e1_displacement_floor": {
            f"{r['embedder']}:{r['dim']}": {"median": r["percentis"]["p50"],
                                            "sigma": r["sigma_deslocamento"],
                                            "n_cycles": r["n_cycles"]}
            for r in e1["per_instrument"]},
        "e4_trigger": {
            "conditions": {
                f"{c['embedder']}:{c['dim']}": {
                    "gap_intensity_media": c["gap_intensity_media"],
                    "gap_intensity_sigma": c["gap_intensity_sigma"],
                    "separacao_covered_vs_heldout": c["separacao_covered_vs_heldout"],
                    "n_amostras": c["n_amostras"], "k": c["k"]}
                for c in e4["conditions"]},
            "rankings": e4["rankings"]},
    }
    write_json(out_path("paper_numbers.json", args.rederive), headline)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
