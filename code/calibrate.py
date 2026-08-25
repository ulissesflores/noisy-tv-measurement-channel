#!/usr/bin/env python3
"""THE PROTOCOL, as a runnable tool: calibrate a curiosity trigger against its own noise.

Point this at an embedder, a memory vault and a repetition-null corpus (the SAME stimulus
answered many times) and it returns the numbers the paper argues every deployed system
owes its readers:

  1. the NOISE FLOOR of the score term the trigger reads --- RMS |cos(q,m) - cos(q',m)|
     over resamplings q,q' of one stimulus and every memory m in the vault;
  2. that floor expressed in SIGNAL UNITS (one day of recency decay, one importance point),
     so "large" and "small" stop being adjectives;
  3. the trigger THRESHOLD in units of the floor --- plus the false-trigger rate an
     existing threshold actually buys, read off the measured null, not assumed;
  4. the CONTENT CONTROL of Section 7.2 of the paper: the same anisotropy statistic on
     content displacements, with the verdict of the exceedance rule --- if resampling does
     not exceed content, there is nothing resampling-specific to attribute.

Why RMS |dcos| and not the displacement 1-cos(q,q'): the trigger does not read the angle
between two generations, it reads how much each memory's score term MOVED. For unit
vectors, cos(q',m) - cos(q,m) = d.m with d = q' - q, so the quantity that competes with
the decay and importance terms is the projection of the displacement onto the vault, which
is smaller than the displacement itself by roughly sqrt(dim). Reporting the displacement
where the score term belongs overstates the noise by that factor. (This correction is a
POST-HOC amendment to the pre-registration --- see data/AMENDMENT-01.md section 1.)

The analytic companion: for m isotropic on the unit sphere, E[(d.m)^2] = ||d||^2 / dim,
so floor_analytic = rms(||d||) / sqrt(dim). Real vaults are NOT isotropic --- they cluster
semantically --- so the measured floor exceeds the analytic one by an ANISOTROPY FACTOR
that this tool reports as a first-class quantity of the instrument+vault pair.

Pairing (fix 4 of the published fix queue). The default is --pairing disjoint: pairs
(0,1), (2,3), ... so no generation enters twice and the calibration set is closer to the
exchangeability a conformal guarantee needs. --pairing consecutive reproduces the sealed
construction (each generation in up to two pairs, 1-dependent); the SEALED
output/calibration.json is regenerated with `--pairing consecutive` --- declared, so the
published floors keep their historical construction --- and records the mode it was built
with. A replicator running the default will get the disjoint construction, on purpose.

    python code/calibrate.py --pairing consecutive        # sealed corpora, k=4, as published
    python code/calibrate.py --topk 8 --trigger-threshold 0.10
    python code/calibrate.py --vault my.jsonl --null mynull.jsonl --instruments hash:32

Stdlib only for the hash instruments; the semantic instrument needs onnxruntime.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from corpus_io import (ROOT, build_instruments, instrument_meta, out_path,  # noqa: E402
                       read_frozen_jsonl, write_json)
from embedders import cosine  # noqa: E402
from permstats import mean, stdev  # noqa: E402
from trigger import (DECAY_BASE_PER_HOUR, IMPORTANCE_SCALE, coverage,  # noqa: E402
                     importance_step, one_day_decay_spread)

SCHEMA_VERSION = "1.1"  # 1.0 -> 1.1 at the B14 re-seal: fix queue 1-5 of paper section 9
# False-trigger rates the protocol reports a threshold for. A system that wants at most 5%
# of its curiosity events to be resampling artefacts must sit at or above q95 of the null.
# Fix 2: the 1% line the paper retired is no longer emitted --- at n around 300 its
# conformal index sits on 2-3 order statistics of the extreme tail, and the paper's own
# coverage-slack rule (below) says n=299 cannot certify it.
TARGET_FALSE_TRIGGER_RATES = (0.10, 0.05)
# Coverage-slack reference row, VERBATIM from Angelopoulos & Bates (2021), Table 1
# ("Calibration set size n(eps) required for coverage slack eps with delta = 0.1 and
# alpha = 0.1"). Cited as the reference table; see coverage_slack() for the exact
# computation this tool prints alongside it.
AB_TABLE1_DELTA010_ALPHA010 = {0.1: 22, 0.05: 102, 0.01: 2491}


def rms(xs: list[float]) -> float:
    return math.sqrt(sum(x * x for x in xs) / len(xs))


def quantile(sorted_xs: list[float], q: float) -> float:
    """Nearest-rank quantile of an ALREADY SORTED list (no numpy; ties are fine here)."""
    if not sorted_xs:
        raise ValueError("empty sample has no quantile")
    i = min(len(sorted_xs) - 1, max(0, math.ceil(q * len(sorted_xs)) - 1))
    return sorted_xs[i]


def conformal_threshold(sorted_xs: list[float], alpha: float) -> float | None:
    """Split-conformal threshold at miscoverage alpha: the ceil((n+1)(1-alpha))-th order
    statistic (Vovk, as presented in Angelopoulos & Bates, 2021, section 3.2).

    Fix 1 of the published fix queue: the previous index was ceil(q*n)-1, which happens to
    coincide with ceil((n+1)(1-alpha))-1 at n=299 for the shipped rates --- an accident,
    not an implementation; the two diverge at other n. Returns None when
    (n+1)(1-alpha) > n, i.e. when n is too small to certify the rate at all.
    """
    n = len(sorted_xs)
    if n == 0:
        raise ValueError("empty sample has no conformal threshold")
    r = math.ceil((n + 1) * (1.0 - alpha))
    if r > n:
        return None
    return sorted_xs[r - 1]


# ------------------------------------------------------------------ coverage slack (fix 3)
# Regularized incomplete beta + inverse, pure stdlib (continued fraction; same numerics as
# the lab's v3_disjoint_ci.py). Needed because the coverage of a split-conformal quantile
# is distributed as Beta(n+1-l, l), l = floor((n+1)*alpha) (Vovk, in A&B 2021 sec. 3.2).
def _betacf(a: float, b: float, x: float, itmax: int = 400, eps: float = 3e-16) -> float:
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 / ((1.0 + aa * d) or 1e-300)
        c = 1.0 + aa / (c if abs(c) > 1e-300 else 1e-300)
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 / ((1.0 + aa * d) or 1e-300)
        c = 1.0 + aa / (c if abs(c) > 1e-300 else 1e-300)
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lb + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def beta_ppf(p: float, a: float, b: float) -> float:
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if betainc(a, b, mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def coverage_slack(n: int, alpha: float, delta: float = 0.10) -> float | None:
    """Coverage slack eps(n): smallest eps with the central (delta/2, 1-delta/2) quantile
    interval of the coverage Beta(n+1-l, l) inside [1-alpha-eps, 1-alpha+eps] --- the
    criterion of A&B's companion code for their Table 1. Documented divergence: the
    published Table 1 was produced by a continuous-n root find over the floor((n+1)alpha)
    sawtooth, so its n(eps) entries are conservative (larger) relative to exact integer
    inversion of this function; the table row ships verbatim as the citable reference
    (AB_TABLE1_DELTA010_ALPHA010) and this function is what the tool computes for ITS n.
    Returns None when floor((n+1)*alpha) < 1 (coverage Beta degenerate)."""
    l = math.floor((n + 1) * alpha)
    if l < 1:
        return None
    a, b = n + 1 - l, l
    lo = beta_ppf(delta / 2.0, a, b)
    hi = beta_ppf(1.0 - delta / 2.0, a, b)
    return max((1.0 - alpha) - lo, hi - (1.0 - alpha))


def make_pairs(qs: list, pairing: str) -> list[tuple]:
    """Fix 4: 'disjoint' pairs (0,1),(2,3),... --- each generation in at most one pair;
    'consecutive' pairs (i,i+1) --- the sealed construction, 1-dependent."""
    if pairing == "consecutive":
        return [(qs[i], qs[i + 1]) for i in range(len(qs) - 1)]
    return [(qs[i], qs[i + 1]) for i in range(0, len(qs) - 1, 2)]


def content_pairs_of(rows: list[dict]) -> list[tuple[int, int]]:
    """Content-displacement pairs, mirroring the lab's B3 (ii-a) construction: held-out
    probes only (when the corpus marks coverage), all unordered pairs of DISTINCT topics
    (when the corpus carries topics; otherwise all unordered pairs)."""
    if rows and "covered_topic" in rows[0]:
        rows_idx = [i for i, r in enumerate(rows) if not r["covered_topic"]]
    else:
        rows_idx = list(range(len(rows)))
    if rows and "topic" in rows[0]:
        return [(i, j) for i, j in itertools.combinations(rows_idx, 2)
                if rows[i].get("topic") != rows[j].get("topic")]
    return list(itertools.combinations(rows_idx, 2))


def aniso_of(pairs_a: list, pairs_b: list, ms: list) -> dict:
    """The B3 estimator on an arbitrary displacement source: measured floor of the score
    term over (a,b) displacement pairs, the isotropic-analytic floor, and their ratio."""
    d_cos = [abs(cosine(b, m) - cosine(a, m))
             for a, b in zip(pairs_a, pairs_b, strict=True) for m in ms]
    sq_disp = [max(0.0, 2.0 - 2.0 * cosine(a, b))
               for a, b in zip(pairs_a, pairs_b, strict=True)]
    dim = len(ms[0])
    analytic = math.sqrt(mean(sq_disp)) / math.sqrt(dim)
    measured = rms(d_cos)
    return {"n_pairs": len(sq_disp), "floor_measured_rms": measured,
            "floor_analytic_isotropic": analytic,
            "anisotropy_factor": measured / analytic if analytic else None}


def calibrate_instrument(emb, null_texts: list[str], vault_texts: list[str],
                         topk: int, threshold: float | None, pairing: str,
                         content_rows: list[dict] | None) -> dict:
    """One instrument's full calibration. Null pairs are the resampling replicates: same
    stimulus in, two generations out, nothing about the world changed."""
    qs = [emb.embed(t) for t in null_texts]
    ms = [emb.embed(t) for t in vault_texts]
    pairs = make_pairs(qs, pairing)
    if not pairs:
        raise SystemExit("[thin] the null corpus needs at least 2 generations")

    # Displacement between resamplings, and the score-term perturbation it induces.
    sq_disp = [max(0.0, 2.0 - 2.0 * cosine(a, b)) for a, b in pairs]  # ||d||^2 = 2-2cos
    d_cos = [abs(cosine(b, m) - cosine(a, m)) for a, b in pairs for m in ms]
    # What the trigger actually reads: top-k coverage, and how much IT moves.
    d_cov = [abs(coverage(b, ms, topk) - coverage(a, ms, topk)) for a, b in pairs]

    dim = len(qs[0])
    disp_rms = math.sqrt(mean(sq_disp))
    floor_analytic = disp_rms / math.sqrt(dim)
    floor_measured = rms(d_cos)
    floor_coverage = rms(d_cov)
    decay, imp = one_day_decay_spread(0.0), importance_step()
    d_cov_sorted = sorted(d_cov)
    n_cal = len(d_cov_sorted)

    row = {
        "dim": dim,
        "pairing": pairing,
        "n_null_generations": len(qs), "n_null_pairs": len(pairs), "n_vault": len(ms),
        "displacement_1_minus_cos_mean": mean([s / 2.0 for s in sq_disp]),  # ||d||^2/2 = 1-cos
        "displacement_norm_rms": disp_rms,
        "floor_score_term_analytic_isotropic": floor_analytic,
        "floor_score_term_measured_rms": floor_measured,
        "anisotropy_factor": floor_measured / floor_analytic if floor_analytic else None,
        "floor_score_term_sd": stdev(d_cos),
        "floor_coverage_topk_rms": floor_coverage,
        "topk": topk,
        "floor_in_signal_units": {
            "per_one_day_decay": floor_measured / decay,
            "per_one_importance_point": floor_measured / imp,
            "coverage_per_one_day_decay": floor_coverage / decay,
        },
        # The actionable half of the protocol: what threshold buys what false-trigger
        # rate. Fix 1: split-conformal index; None = n too small to certify that rate.
        "threshold_for_false_trigger_rate": {
            f"{r:g}": conformal_threshold(d_cov_sorted, r)
            for r in TARGET_FALSE_TRIGGER_RATES
        },
        # Fix 3: the tool prints its coverage slack given n instead of assuming the
        # emitted quantile behaves like an n->inf one.
        "coverage_slack_at_delta_010": {
            f"{r:g}": coverage_slack(n_cal, r) for r in TARGET_FALSE_TRIGGER_RATES
        },
        "coverage_slack_reference": "Angelopoulos & Bates (2021) Table 1 "
                                    "(delta=0.1, alpha=0.1): eps 0.1 -> n=22, "
                                    "0.05 -> 102, 0.01 -> 2491",
    }
    if threshold is not None:
        fired = sum(1 for x in d_cov if x >= threshold)
        row["declared_threshold"] = {
            "value": threshold,
            "in_floor_units": threshold / floor_coverage if floor_coverage else None,
            "false_trigger_rate_on_null": fired / len(d_cov),
            "verdict": "BELOW FLOOR — fires on resampling alone"
                       if threshold < floor_coverage else "above the floor",
        }
    if content_rows:
        # Fix 5: the mandatory control of section 7.2 --- same statistic on content
        # displacements, and the verdict of the exceedance rule.
        idx = content_pairs_of(content_rows)
        if idx:
            es = [emb.embed(r["text"]) for r in content_rows]
            ctrl = aniso_of([es[i] for i, _ in idx], [es[j] for _, j in idx], ms)
            resampling_aniso = row["anisotropy_factor"]
            exceeds = resampling_aniso > ctrl["anisotropy_factor"]
            row["content_control"] = {
                **ctrl,
                "aniso_resampling": resampling_aniso,
                "resampling_exceeds_content": exceeds,
                "verdict": ("resampling exceeds content: a resampling-specific component "
                            "may be attributed" if exceeds else
                            "resampling does NOT exceed content: nothing specific to the "
                            "resampling displacement to attribute (sec. 7.2 rule)"),
            }
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault", type=Path,
                    default=ROOT / "data" / "frozen" / "corpus_e4_vault.jsonl")
    ap.add_argument("--null", type=Path,
                    default=ROOT / "data" / "frozen" / "corpus_e1.jsonl")
    ap.add_argument("--content", type=Path,
                    default=ROOT / "data" / "frozen" / "corpus_e4_probes.jsonl",
                    help="corpus for the content-displacement control (fix 5); "
                         "pass --no-content to skip")
    ap.add_argument("--no-content", action="store_true",
                    help="skip the content-displacement control")
    ap.add_argument("--instruments", default="",
                    help="comma-separated subset of the roster, e.g. hash:32,onnx:384")
    ap.add_argument("--topk", type=int, default=4)
    ap.add_argument("--pairing", choices=("disjoint", "consecutive"), default="disjoint",
                    help="null pair construction (fix 4). Default disjoint: each "
                         "generation in at most one pair, as the exchangeability "
                         "prescription requires. The sealed calibration.json was built "
                         "with --pairing consecutive (historical construction, declared).")
    # Fix 3 (rename): this flag was --threshold, which collided with the 0.10 *rate* in
    # TARGET_FALSE_TRIGGER_RATES --- two incommensurable 0.10s in one CLI.
    ap.add_argument("--trigger-threshold", type=float, default=None,
                    help="a trigger threshold on |delta coverage| to audit against the "
                         "floor (a SCORE cut, not a false-trigger RATE)")
    ap.add_argument("--out", default="calibration.json")
    ap.add_argument("--rederive", action="store_true")
    ap.add_argument("--allow-missing-onnx", action="store_true")
    args = ap.parse_args()

    _, vault = read_frozen_jsonl(args.vault)
    _, cycles = read_frozen_jsonl(args.null)
    content_rows: list[dict] | None = None
    if not args.no_content:
        if args.content.exists():
            _, content_rows = read_frozen_jsonl(args.content)
        elif args.content != ap.get_default("content"):
            raise SystemExit(f"[no-content] {args.content} does not exist")
        else:
            print("[content] default content corpus absent — control skipped "
                  "(pass --content <jsonl> to run it)")
    roster = build_instruments(require_onnx=not args.allow_missing_onnx)
    if args.instruments:
        want = {s.strip() for s in args.instruments.split(",") if s.strip()}
        missing = want - set(roster)
        if missing:
            raise SystemExit(f"[unknown-instrument] {sorted(missing)}; roster: {sorted(roster)}")
        roster = {k: v for k, v in roster.items() if k in want}

    decay, imp = one_day_decay_spread(0.0), importance_step()
    print(f"constants: decay_base={DECAY_BASE_PER_HOUR}/h  importance_scale={IMPORTANCE_SCALE}  "
          f"alpha=beta=gamma=1.0  k={args.topk}  pairing={args.pairing}")
    print(f"signals:   one_day_decay={decay:.6f}  one_importance_point={imp:.6f}\n")
    print(f"{'instrument':<12} {'dim':>4} {'||d||':>7} {'analytic':>9} {'measured':>9} "
          f"{'aniso':>6} {'/decay':>7} {'cov floor':>10}")

    instruments = {}
    for key, emb in sorted(roster.items()):
        row = {**instrument_meta(key, emb),
               **calibrate_instrument(emb, [r["text"] for r in cycles],
                                      [r["text"] for r in vault], args.topk,
                                      args.trigger_threshold, args.pairing,
                                      content_rows)}
        instruments[key] = row
        print(f"{key:<12} {row['dim']:>4} {row['displacement_norm_rms']:>7.4f} "
              f"{row['floor_score_term_analytic_isotropic']:>9.4f} "
              f"{row['floor_score_term_measured_rms']:>9.4f} "
              f"{row['anisotropy_factor']:>6.2f} "
              f"{row['floor_in_signal_units']['per_one_day_decay']:>7.2f} "
              f"{row['floor_coverage_topk_rms']:>10.4f}")
        if "content_control" in row:
            cc = row["content_control"]
            print(f"{'':<12} content control: aniso resampling "
                  f"{cc['aniso_resampling']:.4f} vs content "
                  f"{cc['anisotropy_factor']:.4f} (n={cc['n_pairs']}) -> "
                  f"{'EXCEEDS' if cc['resampling_exceeds_content'] else 'does NOT exceed'}")

    any_row = next(iter(instruments.values()), None)
    if any_row:
        n_cal = any_row["n_null_pairs"]
        slacks = "  ".join(
            f"alpha={r:g}: eps={coverage_slack(n_cal, r):.3f}"
            if coverage_slack(n_cal, r) is not None else f"alpha={r:g}: eps=n/a"
            for r in TARGET_FALSE_TRIGGER_RATES)
        print(f"\ncoverage slack at n={n_cal} (delta=0.1): {slacks}")
        print("reference: A&B (2021) Table 1 (delta=0.1, alpha=0.1): "
              "eps 0.1 -> n=22, 0.05 -> 102, 0.01 -> 2491")

    write_json(out_path(args.out, args.rederive), {
        "schema_version": SCHEMA_VERSION,
        "family": "calibration_protocol",
        "pairing": args.pairing,
        "corpora": {"vault": str(args.vault.relative_to(ROOT)),
                    "null": str(args.null.relative_to(ROOT)),
                    "content": (str(args.content.relative_to(ROOT))
                                if content_rows else None),
                    "n_vault": len(vault), "n_null": len(cycles)},
        "constants": {"decay_base_per_hour": DECAY_BASE_PER_HOUR,
                      "importance_scale": IMPORTANCE_SCALE,
                      "alpha": 1.0, "beta": 1.0, "gamma": 1.0, "topk": args.topk,
                      "one_day_decay_spread_at_age0": decay, "importance_step": imp},
        "instruments": instruments,
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
