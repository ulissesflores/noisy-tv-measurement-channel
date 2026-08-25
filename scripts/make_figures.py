#!/usr/bin/env python3
"""Regenerate the paper figures from the sealed scores (English labels).

Default mode writes into output/figures-replicated/ — NEVER over the sealed
output/figures/ (disjointness is a tested invariant). The sealed figures are produced
once, at D05c, with --publish. Inputs: output/{noise_floor,e1_null,e4_ablation}.json
(sealed scores stage) and, when present, the declared-instance export
data/frozen/instance-evidence/noise_floor_declared__*.json. Missing inputs fail loudly.

    python scripts/make_figures.py [--publish]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

FIG1 = "fig1_noise_floor_vs_signals.png"
FIG2 = "fig2_e4_trigger_ablation.png"
FIG3 = "fig3_e1_repetition_null.png"


def load_scores() -> dict:
    out, missing = {}, []
    for name in ("noise_floor", "e1_null", "e4_ablation"):
        p = ROOT / "output" / f"{name}.json"
        if p.exists():
            out[name] = json.loads(p.read_text(encoding="utf-8"))
        else:
            missing.append(str(p))
    if missing:
        raise SystemExit("[missing] sealed scores not found:\n  " + "\n  ".join(missing) +
                         "\n  (run the analyzers in code/ first — D05b)")
    return out


def load_declared() -> list[dict]:
    hits = sorted((ROOT / "data" / "frozen" / "instance-evidence")
                  .glob("noise_floor_declared__*.json"))
    if not hits:
        print("[note] no declared-instance export yet — figure 1 shows the harness only")
        return []
    return json.loads(hits[-1].read_text(encoding="utf-8"))["records"]


def key(row: dict) -> str:
    return f"{row['embedder']}:{row['dim']}"


def fig1_noise_floor(nf: dict, declared: list[dict], outdir: Path) -> None:
    """Cross-pair cosine spread per instrument, against the two score-channel signals.

    Honesty constraint baked into the drawing: for the HASH instruments this spread IS the
    noise floor (they are non-semantic by construction, so any cosine between distinct texts
    is instrument noise). For the SEMANTIC instrument the same statistic mixes real
    between-topic variation with noise, so its bar is hatched and named differently — the
    clean noise measure for that instrument is the repetition null (figure 3)."""
    rows = [(f"{key(r)}\n(harness)", r["sigma_cos_ruido"], "#4878cf",
             r["embedder"] == "onnx") for r in nf["instruments"]]
    rows += [(f"{key(r)}\n(measured\ninstance)", r["sigma_cos_ruido"], "#d1615d",
              r["embedder"] == "onnx") for r in declared]
    labels, values, colors, semantic = zip(*rows, strict=True)

    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    bars = ax.bar(range(len(values)), values, color=colors,
                  hatch=["//" if s else "" for s in semantic], edgecolor="white")
    for b, v in zip(bars, values, strict=True):
        ax.annotate(f"{v:.3f}", (b.get_x() + b.get_width() / 2, v),
                    ha="center", va="bottom", fontsize=9)
    sig = nf["signals"]
    ax.axhline(sig["one_day_decay_spread_at_age0"], ls="--", color="#333333", lw=1,
               label=f"one day of decay ({sig['one_day_decay_spread_at_age0']:.3f})")
    ax.axhline(sig["importance_step"], ls=":", color="#333333", lw=1,
               label=f"one importance point ({sig['importance_step']:.3f})")
    ax.bar(0, 0, color="none", hatch="//", edgecolor="#555555",
           label="semantic embedder: mixes topic variation,\nnot a pure noise floor (see figure 3)")
    ax.set_xticks(range(len(labels)), labels, fontsize=8.5)
    ax.set_ylabel("cosine spread $\\sigma$ over unrelated pairs")
    ax.set_title("Instrument cosine spread vs. the score signals it competes with")
    ax.set_ylim(0, max(values) * 1.42)
    ax.legend(loc="upper center", fontsize=8, ncol=1, framealpha=0.95)
    fig.tight_layout()
    fig.savefig(outdir / FIG1, dpi=200)
    plt.close(fig)


def fig2_ablation(e4: dict, outdir: Path) -> None:
    conds = e4["conditions"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.2))

    labels = [key(c) for c in conds]
    means = [c["gap_intensity_media"] for c in conds]
    sigmas = [c["gap_intensity_sigma"] for c in conds]
    ax1.bar(labels, means, yerr=sigmas, capsize=4, color="#4878cf")
    ax1.set_ylabel("trigger intensity $4g(1-g)$")
    ax1.set_title("(a) Trigger intensity by instrument")

    by_key = {key(c): c for c in conds}
    pair = ("hash:32", "onnx:384")
    if all(k in by_key for k in pair):
        a = [r["gap_intensity"] for r in by_key[pair[0]]["per_probe"]]
        b = [r["gap_intensity"] for r in by_key[pair[1]]["per_probe"]]
        ra = [sorted(a).index(v) + 1 for v in a]
        rb = [sorted(b).index(v) + 1 for v in b]
        covered = [r["covered_topic"] for r in by_key[pair[0]]["per_probe"]]
        for cov, marker, label in ((True, "o", "covered topic"), (False, "s", "held-out topic")):
            xs = [x for x, c in zip(ra, covered, strict=True) if c == cov]
            ys = [y for y, c in zip(rb, covered, strict=True) if c == cov]
            ax2.scatter(xs, ys, marker=marker, alpha=0.8, label=label)
        stats = e4["rankings"].get(f"{pair[0]}__vs__{pair[1]}", {})
        rho = stats.get("ranking_spearman_rho")
        p = stats.get("ranking_p_perm")
        ax2.set_title(f"(b) Probe ranking: {pair[0]} vs {pair[1]}\n"
                      f"Spearman $\\rho$={rho:.3f}, permutation p={p:.4f}")
        ax2.set_xlabel(f"rank under {pair[0]}")
        ax2.set_ylabel(f"rank under {pair[1]}")
        ax2.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(outdir / FIG2, dpi=200)
    plt.close(fig)


def fig3_null(e1: dict, nf: dict, outdir: Path) -> None:
    rows = e1["per_instrument"]
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    sig = nf["signals"]
    ax.axhline(sig["one_day_decay_spread_at_age0"], ls="--", color="#333333", lw=1,
               label=f"one day of decay ({sig['one_day_decay_spread_at_age0']:.3f})")
    ax.axhline(sig["importance_step"], ls=":", color="#333333", lw=1,
               label=f"one importance point ({sig['importance_step']:.3f})")
    for i, r in enumerate(rows):
        p = r["percentis"]
        ax.plot([i, i], [p["p5"], p["p95"]], color="#333333", lw=1)
        ax.add_patch(plt.Rectangle((i - 0.18, p["p25"]), 0.36, p["p75"] - p["p25"],
                                   facecolor="#4878cf", alpha=0.7))
        ax.plot([i - 0.18, i + 0.18], [p["p50"], p["p50"]], color="#111111", lw=2)
    ax.set_xticks(range(len(rows)), [key(r) for r in rows])
    ax.set_ylabel("per-cycle displacement $1-\\cos$")
    ax.set_title(f"Repetition null: displacement floor under an identical stimulus\n"
                 f"(n={rows[0]['n_cycles']} cycles; box = p25–p75, whiskers = p5–p95)")
    ax.set_ylim(0, None)
    ax.legend(loc="center right", fontsize=9)
    fig.tight_layout()
    fig.savefig(outdir / FIG3, dpi=200)
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--publish", action="store_true",
                    help="write the SEALED figures into output/figures/ (D05c, once)")
    args = ap.parse_args()

    outdir = ROOT / "output" / ("figures" if args.publish else "figures-replicated")
    outdir.mkdir(parents=True, exist_ok=True)
    scores = load_scores()
    fig1_noise_floor(scores["noise_floor"], load_declared(), outdir)
    fig2_ablation(scores["e4_ablation"], outdir)
    fig3_null(scores["e1_null"], scores["noise_floor"], outdir)
    print(f"[figures] 3 written to {outdir.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
