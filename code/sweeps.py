#!/usr/bin/env python3
"""The five sweeps behind the paper's figures: how the noise floor moves with the knobs.

Each sweep varies ONE property of the measurement channel and reports the floor the trigger
would have to clear. Together they answer the question a practitioner actually has --- "how
bad is this for MY configuration?" --- without re-running anyone's agent.

  1. dim        floor vs embedding dimension (hash instruments, analytic + measured, plus
                the semantic instrument as the single point its model provides)
  2. temperature  floor vs sampling temperature (needs the per-tau null corpora)
  3. topk       floor vs the k of top-k coverage --- how much averaging damps the floor
  4. vault      floor vs |V| --- how many memories before the estimate stops moving
  5. threshold  false-trigger rate vs threshold --- the operating curve of the trigger

Embeddings are computed once per (instrument, text) and reused across sweeps 3-5, which
only re-slice the same vectors; that is what keeps the semantic instrument affordable.

    python code/sweeps.py                    # all sweeps that have their corpora
    python code/sweeps.py --only dim,topk
    python code/sweeps.py --rederive         # replication side, disjoint output dir
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calibrate import quantile, rms  # noqa: E402
from corpus_io import (ROOT, build_instruments, out_path, read_frozen_jsonl,  # noqa: E402
                       write_json)
from embedders import HashEmbedder, cosine  # noqa: E402
from permstats import mean  # noqa: E402
from trigger import (DECAY_BASE_PER_HOUR, IMPORTANCE_SCALE, coverage,  # noqa: E402
                     importance_step, one_day_decay_spread)

SCHEMA_VERSION = "1.0"
DIMS = (16, 32, 64, 128, 256, 384, 768)
TOPKS = (1, 2, 4, 8, 16)
VAULT_SIZES = (15, 30, 60, 120)
TAUS = (0.0, 0.3, 0.6, 0.8, 1.0, 1.2)
THRESHOLDS = tuple(i / 200.0 for i in range(1, 61))  # 0.005 .. 0.300
SWEEPS = ("dim", "temperature", "topk", "vault", "threshold")


def floor_stats(qs: list[list[float]], ms: list[list[float]], topk: int) -> dict:
    """Core measurement, shared by every sweep: displacement between consecutive
    resamplings, the score-term perturbation it induces, and the top-k coverage floor."""
    pairs = [(qs[i], qs[i + 1]) for i in range(len(qs) - 1)]
    sq_disp = [max(0.0, 2.0 - 2.0 * cosine(a, b)) for a, b in pairs]
    d_cos = [abs(cosine(b, m) - cosine(a, m)) for a, b in pairs for m in ms]
    d_cov = [abs(coverage(b, ms, topk) - coverage(a, ms, topk)) for a, b in pairs]
    dim = len(qs[0])
    disp_rms = math.sqrt(mean(sq_disp))
    analytic = disp_rms / math.sqrt(dim)
    measured = rms(d_cos)
    return {"dim": dim, "n_pairs": len(pairs), "n_vault": len(ms), "topk": topk,
            "displacement_norm_rms": disp_rms,
            "floor_analytic_isotropic": analytic,
            "floor_measured_rms": measured,
            "anisotropy_factor": measured / analytic if analytic else None,
            "floor_coverage_rms": rms(d_cov),
            "floor_coverage_median": sorted(d_cov)[len(d_cov) // 2],
            "_d_cov": d_cov}


def strip(row: dict) -> dict:
    return {k: v for k, v in row.items() if not k.startswith("_")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", default="", help=f"comma-separated subset of {SWEEPS}")
    ap.add_argument("--rederive", action="store_true")
    ap.add_argument("--allow-missing-onnx", action="store_true")
    ap.add_argument("--out", default="sweeps.json")
    args = ap.parse_args()
    want = {s.strip() for s in args.only.split(",") if s.strip()} or set(SWEEPS)
    unknown = want - set(SWEEPS)
    if unknown:
        raise SystemExit(f"[unknown-sweep] {sorted(unknown)}; known: {list(SWEEPS)}")

    frozen = ROOT / "data" / "frozen"
    _, vault = read_frozen_jsonl(frozen / "corpus_e4_vault.jsonl")
    _, cycles = read_frozen_jsonl(frozen / "corpus_e1.jsonl")
    vault_texts = [r["text"] for r in vault]
    null_texts = [r["text"] for r in cycles]

    ext = frozen / "sweeps" / "corpus_e4_vault_ext060.jsonl"
    if ext.exists():
        _, vault_ext = read_frozen_jsonl(ext)
        vault_texts_120 = vault_texts + [r["text"] for r in vault_ext]
    else:
        vault_texts_120 = vault_texts
        print(f"[warn] {ext.name} absent — vault sweep caps at |V|={len(vault_texts)}")

    roster = build_instruments(require_onnx=not args.allow_missing_onnx)
    decay, imp = one_day_decay_spread(0.0), importance_step()
    out: dict = {"schema_version": SCHEMA_VERSION, "family": "sweeps",
                 "constants": {"decay_base_per_hour": DECAY_BASE_PER_HOUR,
                               "importance_scale": IMPORTANCE_SCALE,
                               "alpha": 1.0, "beta": 1.0, "gamma": 1.0,
                               "one_day_decay_spread_at_age0": decay,
                               "importance_step": imp},
                 "grids": {"dims": list(DIMS), "topks": list(TOPKS),
                           "vault_sizes": list(VAULT_SIZES), "taus": list(TAUS),
                           "n_thresholds": len(THRESHOLDS)}}

    # Base embeddings of the sealed corpora, reused by sweeps 3-5. Built only when a sweep
    # that needs them was asked for: the 'dim' sweep builds its own hash instruments and
    # must not pay for embedding the corpora with the semantic model it never uses.
    base: dict[str, dict] = {}
    if want - {"dim"}:
        for key, emb in sorted(roster.items()):
            base[key] = {"q": [emb.embed(t) for t in null_texts],
                         "m120": [emb.embed(t) for t in vault_texts_120]}
            print(f"[embed] {key}: {len(null_texts)} null + {len(vault_texts_120)} vault")

    if "dim" in want:
        rows = []
        for d in DIMS:
            he = HashEmbedder(d)
            r = floor_stats([he.embed(t) for t in null_texts],
                            [he.embed(t) for t in vault_texts], topk=4)
            rows.append({"instrument": f"hash:{d}", **strip(r)})
            print(f"  dim hash:{d}: analytic={r['floor_analytic_isotropic']:.4f} "
                  f"measured={r['floor_measured_rms']:.4f} aniso={r['anisotropy_factor']:.2f}")
        for key in sorted(k for k in roster if k.startswith("onnx")):
            r = floor_stats(base[key]["q"], base[key]["m120"][:len(vault_texts)], topk=4)
            rows.append({"instrument": key, **strip(r)})
            print(f"  dim {key}: analytic={r['floor_analytic_isotropic']:.4f} "
                  f"measured={r['floor_measured_rms']:.4f} aniso={r['anisotropy_factor']:.2f}")
        out["dim"] = rows

    if "temperature" in want:
        rows, missing = [], []
        for tau in TAUS:
            path = (frozen / "corpus_e1.jsonl" if tau == 0.8
                    else frozen / "sweeps" / f"corpus_e1_tau{tau}.jsonl")
            if not path.exists():
                missing.append(f"tau={tau}")
                continue
            _, recs = read_frozen_jsonl(path)
            texts = [r["text"] for r in recs]
            for key, emb in sorted(roster.items()):
                r = floor_stats([emb.embed(t) for t in texts],
                                base[key]["m120"][:len(vault_texts)], topk=4)
                rows.append({"instrument": key, "temperature": tau,
                             "corpus": str(path.relative_to(ROOT)), **strip(r)})
                print(f"  tau={tau} {key}: measured={r['floor_measured_rms']:.4f} "
                      f"cov={r['floor_coverage_rms']:.4f}")
        out["temperature"] = rows
        if missing:
            out["temperature_missing"] = missing
            print(f"[warn] temperature sweep incomplete: {missing}")

    if "topk" in want:
        rows = []
        for key in sorted(base):
            for k in TOPKS:
                r = floor_stats(base[key]["q"], base[key]["m120"][:len(vault_texts)], topk=k)
                rows.append({"instrument": key, **strip(r)})
                print(f"  topk {key} k={k}: cov floor={r['floor_coverage_rms']:.4f}")
        out["topk"] = rows

    if "vault" in want:
        rows = []
        for key in sorted(base):
            for n in VAULT_SIZES:
                if n > len(base[key]["m120"]):
                    continue
                r = floor_stats(base[key]["q"], base[key]["m120"][:n], topk=4)
                rows.append({"instrument": key, **strip(r)})
                print(f"  vault {key} |V|={n}: measured={r['floor_measured_rms']:.4f} "
                      f"cov={r['floor_coverage_rms']:.4f}")
        out["vault"] = rows

    if "threshold" in want:
        rows = []
        for key in sorted(base):
            r = floor_stats(base[key]["q"], base[key]["m120"][:len(vault_texts)], topk=4)
            d_cov, n = r["_d_cov"], len(r["_d_cov"])
            curve = [{"threshold": t,
                      "false_trigger_rate": sum(1 for x in d_cov if x >= t) / n}
                     for t in THRESHOLDS]
            srt = sorted(d_cov)
            rows.append({"instrument": key, "floor_coverage_rms": r["floor_coverage_rms"],
                         "curve": curve,
                         "threshold_for_rate": {f"{p:g}": quantile(srt, 1.0 - p)
                                                for p in (0.10, 0.05, 0.01)}})
            print(f"  threshold {key}: FTR@0.10={sum(1 for x in d_cov if x >= 0.10)/n:.4f}")
        out["threshold"] = rows

    write_json(out_path(args.out, args.rederive), out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
