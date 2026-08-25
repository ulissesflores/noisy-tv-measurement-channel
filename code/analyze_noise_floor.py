#!/usr/bin/env python3
"""Re-derive the measurement channel's noise floor and compare it with the score signals.

For every instrument in the roster: cosine over UNRELATED text pairs (vault notes from
different topics — the instrument sees texts with no semantic relation, so the cosine
distribution IS the instrument's noise). Reports sigma, percentiles and, for the hash
instruments, the analytic floor 1/sqrt(dim). The score channel passes cosine through with
weight alpha=1, so sigma is directly comparable with the two signals: one day of decay
(0.1134 at reference age 0) and one importance point (0.100).

    python code/analyze_noise_floor.py [--rederive] [--allow-missing-onnx] [--max-pairs 2000]
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from corpus_io import (ROOT, build_instruments, instrument_meta, out_path,  # noqa: E402
                       read_frozen_jsonl, write_json)
from embedders import cosine  # noqa: E402
from permstats import mean, percentiles_p5_p95, stdev  # noqa: E402
from trigger import importance_step, one_day_decay_spread  # noqa: E402

SCHEMA_VERSION = "1.0"


def unrelated_pairs(records: list[dict], max_pairs: int) -> list[tuple[str, str]]:
    pairs = [(a["text"], b["text"])
             for i, a in enumerate(records) for b in records[i + 1:]
             if a["topic"] != b["topic"]]
    if len(pairs) < 2:
        raise SystemExit(f"[thin] only {len(pairs)} unrelated pairs in the vault corpus")
    return pairs[:max_pairs]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rederive", action="store_true",
                    help="write into output/rederived/ (replication side)")
    ap.add_argument("--allow-missing-onnx", action="store_true")
    ap.add_argument("--max-pairs", type=int, default=2000)
    args = ap.parse_args()

    head, vault = read_frozen_jsonl(ROOT / "data" / "frozen" / "corpus_e4_vault.jsonl")
    pairs = unrelated_pairs(vault, args.max_pairs)
    roster = build_instruments(require_onnx=not args.allow_missing_onnx)

    instruments = []
    for key, emb in sorted(roster.items()):
        cache = {}
        for a, b in pairs:
            for t in (a, b):
                if t not in cache:
                    cache[t] = emb.embed(t)
        cos = [cosine(cache[a], cache[b]) for a, b in pairs]
        row = {**instrument_meta(key, emb),
               "n_pairs": len(cos),
               "cos_media": mean(cos),
               "sigma_cos_ruido": stdev(cos),
               "percentis": percentiles_p5_p95(cos)}
        if row["embedder"] == "hash":
            row["analytic_floor_1_over_sqrt_d"] = 1.0 / math.sqrt(row["dim"])
        instruments.append(row)
        print(f"  {key}: sigma={row['sigma_cos_ruido']:.4f} (n={row['n_pairs']})")

    write_json(out_path("noise_floor.json", args.rederive), {
        "schema_version": SCHEMA_VERSION,
        "family": "harness",
        "corpus": {"file": "data/frozen/corpus_e4_vault.jsonl",
                   "generator": head["generator"], "n_records": len(vault)},
        "instruments": instruments,
        "signals": {"one_day_decay_spread_at_age0": one_day_decay_spread(0.0),
                    "importance_step": importance_step(),
                    "score_channel_note": "alpha=1: cosine noise passes into the score 1:1"},
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
