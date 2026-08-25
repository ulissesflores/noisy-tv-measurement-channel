#!/usr/bin/env python3
"""E1 — repetition null: the displacement floor under an IDENTICAL stimulus.

Every cycle in corpus_e1.jsonl answered the same prompt at the pre-registered temperature;
any embedding displacement between successive cycles is sampling noise seen through the
instrument, not epistemic change. Reports, per instrument, the per-cycle displacement
(1 - cosine of successive outputs): sigma, percentiles, n. Mirrors the aggregate fields of
the e1_null_repetition export class so harness and instance numbers read side by side.

    python code/analyze_e1_null.py [--rederive] [--allow-missing-onnx]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from corpus_io import (ROOT, build_instruments, instrument_meta, out_path,  # noqa: E402
                       read_frozen_jsonl, write_json)
from embedders import cosine  # noqa: E402
from permstats import mean, percentiles_p5_p95, stdev  # noqa: E402

SCHEMA_VERSION = "1.0"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rederive", action="store_true")
    ap.add_argument("--allow-missing-onnx", action="store_true")
    args = ap.parse_args()

    head, records = read_frozen_jsonl(ROOT / "data" / "frozen" / "corpus_e1.jsonl")
    records = sorted(records, key=lambda r: r["cycle"])
    if len(records) < 3:
        raise SystemExit(f"[thin] {len(records)} cycles is not a null distribution")
    texts = [r["text"] for r in records]
    roster = build_instruments(require_onnx=not args.allow_missing_onnx)

    per_instrument = []
    for key, emb in sorted(roster.items()):
        vecs = [emb.embed(t) for t in texts]
        disp = [1.0 - cosine(vecs[i], vecs[i + 1]) for i in range(len(vecs) - 1)]
        row = {**instrument_meta(key, emb),
               "n_cycles": len(records),
               "n_pairs": len(disp),
               "deslocamento_media": mean(disp),
               "sigma_deslocamento": stdev(disp),
               "percentis": percentiles_p5_p95(disp)}
        per_instrument.append(row)
        print(f"  {key}: displacement floor median={row['percentis']['p50']:.4f} "
              f"sigma={row['sigma_deslocamento']:.4f}")

    write_json(out_path("e1_null.json", args.rederive), {
        "schema_version": SCHEMA_VERSION,
        "family": "harness",
        "corpus": {"file": "data/frozen/corpus_e1.jsonl",
                   "generator": head["generator"], "n_records": len(records)},
        "per_instrument": per_instrument,
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
