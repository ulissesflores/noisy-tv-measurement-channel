#!/usr/bin/env python3
"""E4 — trigger ablation: does the motivational trigger survive a change of instrument?

For every probe draft, computes coverage (mean top-k cosine vs the vault), gap and
gap_intensity under each instrument, then asks the paper's question at the TRIGGER level:
do hash-32 and onnx-384 rank the probes the same way (Spearman rho, permutation p)?
hash-384 isolates dimension from semantics. Also reports the separation the trigger
should see (covered vs held-out topics) per instrument — a trigger reading noise shows no
separation. Mirrors the aggregate fields of the e4_trigger_ablation export class.

    python code/analyze_e4_ablation.py [--rederive] [--allow-missing-onnx] [--k 4]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from corpus_io import (ROOT, build_instruments, instrument_meta, out_path,  # noqa: E402
                       read_frozen_jsonl, write_json)
from permstats import mean, perm_pvalue_spearman, spearman_rho, stdev  # noqa: E402
from trigger import coverage, gap_from_coverage, gap_intensity  # noqa: E402

SCHEMA_VERSION = "1.0"
N_PERM = 10000
PERM_SEED = 20260802


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rederive", action="store_true")
    ap.add_argument("--allow-missing-onnx", action="store_true")
    ap.add_argument("--k", type=int, default=4, help="top-k for coverage (pre-registered)")
    args = ap.parse_args()

    vhead, vault = read_frozen_jsonl(ROOT / "data" / "frozen" / "corpus_e4_vault.jsonl")
    phead, probes = read_frozen_jsonl(ROOT / "data" / "frozen" / "corpus_e4_probes.jsonl")
    probes = sorted(probes, key=lambda r: r["probe_id"])
    roster = build_instruments(require_onnx=not args.allow_missing_onnx)

    conditions, intensities = [], {}
    for key, emb in sorted(roster.items()):
        vault_vecs = [emb.embed(r["text"]) for r in vault]
        rows = []
        for p in probes:
            cov = coverage(emb.embed(p["text"]), vault_vecs, args.k)
            g = gap_from_coverage(cov)
            rows.append({"probe_id": p["probe_id"], "covered_topic": p["covered_topic"],
                         "coverage": cov, "gap": g, "gap_intensity": gap_intensity(g)})
        gi = [r["gap_intensity"] for r in rows]
        gaps_cov = [r["gap"] for r in rows if r["covered_topic"]]
        gaps_out = [r["gap"] for r in rows if not r["covered_topic"]]
        conditions.append({**instrument_meta(key, emb),
                           "k": args.k,
                           "n_amostras": len(rows),
                           "gap_intensity_media": mean(gi),
                           "gap_intensity_sigma": stdev(gi),
                           "gap_media_covered": mean(gaps_cov),
                           "gap_media_heldout": mean(gaps_out),
                           "separacao_covered_vs_heldout": mean(gaps_out) - mean(gaps_cov),
                           "per_probe": rows})
        intensities[key] = gi
        print(f"  {key}: intensity {mean(gi):.4f}+/-{stdev(gi):.4f}  "
              f"separation {mean(gaps_out) - mean(gaps_cov):+.4f}")

    rankings = {}
    for a, b in (("hash:32", "onnx:384"), ("hash:384", "onnx:384"), ("hash:32", "hash:384")):
        if a in intensities and b in intensities:
            rho = spearman_rho(intensities[a], intensities[b])
            p = perm_pvalue_spearman(intensities[a], intensities[b], N_PERM, PERM_SEED)
            rankings[f"{a}__vs__{b}"] = {"ranking_spearman_rho": rho, "ranking_p_perm": p,
                                         "n_perm": N_PERM, "perm_seed": PERM_SEED}
            print(f"  ranking {a} vs {b}: rho={rho:.4f} p_perm={p:.5f}")

    write_json(out_path("e4_ablation.json", args.rederive), {
        "schema_version": SCHEMA_VERSION,
        "family": "harness",
        "corpus": {"vault": {"file": "data/frozen/corpus_e4_vault.jsonl",
                             "generator": vhead["generator"], "n_records": len(vault)},
                   "probes": {"file": "data/frozen/corpus_e4_probes.jsonl",
                              "generator": phead["generator"], "n_records": len(probes)}},
        "conditions": conditions,
        "rankings": rankings,
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
