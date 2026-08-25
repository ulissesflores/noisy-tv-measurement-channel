#!/usr/bin/env python3
# Repo-shipped copy of the internal lab analysis (B14 re-seal, 2026-08-13).
# Identical numerics; only paths were adapted. Default output goes to
# analysis/replicated/ (NEVER over the sealed JSONs); pass --publish to
# regenerate the sealed copies deliberately at a re-seal.
"""B3 — teste discriminante de C1 (diagnostico READ-ONLY sobre o corpus selado).

Spec e os 4 branches estao em analysis/spec/B3-SPEC-2026-08-03.md, escritos ANTES
desta execucao. Le corpora selados; saida via OUT (replicated/ por default, --publish
regenera o JSON selado num re-selo).

aniso = rms_{pares,m}|cos(b,m)-cos(a,m)| / (rms_pares(||d||)/sqrt(dim))   (identico a calibrate.py)
aniso^2 = dim * tr(Sigma_w M),  Sigma_w = sum_i w_i dhat_i dhat_i^T, w_i propto ||d_i||^2
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = HERE if "--publish" in sys.argv else HERE / "replicated"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(REPO / "code"))
from corpus_io import build_instruments, read_frozen_jsonl  # noqa: E402

TOL = 1e-3
PUBLISHED = {"hash:32": 0.9966, "hash:384": 1.0009, "onnx:384": 1.8201}


def embed_all(emb, texts: list[str]) -> np.ndarray:
    return np.array([emb.embed(t) for t in texts], dtype=np.float64)


def aniso(A: np.ndarray, B: np.ndarray, Mrows: np.ndarray) -> dict:
    """A,B: (n,d) endpoints of each pair (unit rows). Mrows: (|V|,d) unit vault rows."""
    D = B - A                                   # (n,d) displacements
    sq = (D * D).sum(axis=1)                    # ||delta||^2
    proj = D @ Mrows.T                          # (n,|V|)  = delta . mhat
    measured = float(np.sqrt((proj ** 2).mean()))
    d = A.shape[1]
    analytic = float(np.sqrt(sq.mean() / d))
    return {"n_pairs": int(len(D)), "dim": d,
            "disp_norm_rms": float(np.sqrt(sq.mean())),
            "cos_pair_mean": float((A * B).sum(axis=1).mean()),
            "floor_measured": measured, "floor_analytic": analytic,
            "aniso": measured / analytic}


def sigma_w(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """||delta||^2-weighted second moment of the UNIT displacements; trace 1."""
    D = B - A
    S = D.T @ D                                 # sum_i d_i d_i^T
    return S / np.trace(S)


def participation(lams: np.ndarray) -> float:
    lams = lams / lams.sum()
    return float(1.0 / (lams ** 2).sum())


def main() -> int:
    hdr_e1, e1 = read_frozen_jsonl(REPO / "data/frozen/corpus_e1.jsonl")
    _, vault = read_frozen_jsonl(REPO / "data/frozen/corpus_e4_vault.jsonl")
    _, probes = read_frozen_jsonl(REPO / "data/frozen/corpus_e4_probes.jsonl")
    e1_txt = [r["text"] for r in e1]
    vault_txt = [r["text"] for r in vault]
    vault_topic = [r.get("topic") for r in vault]
    held = [r for r in probes if not r["covered_topic"]]
    cov = [r for r in probes if r["covered_topic"]]
    print(f"corpora: e1={len(e1_txt)} vault={len(vault_txt)} probes held={len(held)} cov={len(cov)}")

    e1_sub = e1_txt[::15][:20]                  # deterministic 20-text slice for (ii-b)
    out: dict = {"sources": {"e1": len(e1_txt), "vault": len(vault_txt),
                             "probes_heldout": len(held), "probes_covered": len(cov),
                             "e1_slice_for_iib": len(e1_sub)}, "instruments": {}}

    roster = build_instruments(require_onnx=True)
    for key in ("hash:32", "hash:384", "onnx:384"):
        emb = roster[key]
        print(f"\n=== {key} ===")
        E1 = embed_all(emb, e1_txt)
        V = embed_all(emb, vault_txt)
        res: dict = {}

        # (i) resampling displacement — must reproduce the published anisotropy
        res["i_resampling"] = aniso(E1[:-1], E1[1:], V)
        got, want = res["i_resampling"]["aniso"], PUBLISHED[key]
        assert abs(got - want) < TOL, f"GATE FAIL {key}: {got:.4f} vs published {want}"
        print(f"  (i)  resampling      aniso={got:.4f}  [gate ok vs {want}]")

        # (ii) content displacements
        def pairs_of(rows, texts):
            E = embed_all(emb, texts)
            idx = [(i, j) for i, j in itertools.combinations(range(len(rows)), 2)
                   if rows[i]["topic"] != rows[j]["topic"]]
            return E[[i for i, _ in idx]], E[[j for _, j in idx]]

        A, B = pairs_of(held, [r["text"] for r in held])
        res["iia_probe_heldout_x_heldout"] = aniso(A, B, V)
        P = embed_all(emb, [r["text"] for r in held])
        S = embed_all(emb, e1_sub)
        ia, ib = zip(*[(i, j) for i in range(len(P)) for j in range(len(S))])
        res["iib_probe_heldout_x_e1"] = aniso(P[list(ia)], S[list(ib)], V)
        A, B = pairs_of(cov, [r["text"] for r in cov])
        res["iic_probe_covered_x_covered"] = aniso(A, B, V)
        vrows = [{"topic": t} for t in vault_topic]
        A, B = pairs_of(vrows, vault_txt)
        res["iid_vault_x_vault_TAUTOLOGICAL"] = aniso(A, B, V)
        for k in ("iia_probe_heldout_x_heldout", "iib_probe_heldout_x_e1",
                  "iic_probe_covered_x_covered", "iid_vault_x_vault_TAUTOLOGICAL"):
            r = res[k]
            print(f"  {k:<38} n={r['n_pairs']:>5} cos_pair={r['cos_pair_mean']:+.4f} "
                  f"aniso={r['aniso']:.4f}")

        # (ctrl) isotropic gaussian displacement — estimator non-bias check, NOT a discriminant
        rng = np.random.default_rng(20260803)
        d = V.shape[1]
        Z = rng.standard_normal((299, d))
        res["ctrl_isotropic_gaussian"] = aniso(np.zeros_like(Z), Z, V)
        print(f"  (ctrl) isotropic gaussian delta   aniso="
              f"{res['ctrl_isotropic_gaussian']['aniso']:.4f}  (non-bias check)")

        # (iii) spectra
        M = (V.T @ V) / len(V)
        lam_M, vec_M = np.linalg.eigh(M)
        lam_M, vec_M = lam_M[::-1], vec_M[:, ::-1]
        Sw = sigma_w(E1[:-1], E1[1:])
        lam_S, vec_S = np.linalg.eigh(Sw)
        lam_S, vec_S = lam_S[::-1], vec_S[:, ::-1]
        k_delta = participation(np.clip(lam_S, 0, None))
        k = max(1, min(d, int(round(k_delta))))
        Pk = vec_S[:, :k]
        aniso2_sub = d * float(np.trace(Pk.T @ M @ Pk)) / k
        mu = V.mean(axis=0)
        mu = mu / np.linalg.norm(mu)
        enrich = np.array([d * float(vec_M[:, i] @ Sw @ vec_M[:, i]) for i in range(min(10, d))])
        res["iii_spectra"] = {
            "trace_M": float(np.trace(M)), "d_eff_M": participation(np.clip(lam_M, 0, None)),
            "lam_M_top5": [float(x) for x in lam_M[:5]],
            "k_delta": k_delta, "k_used": k,
            "aniso2_measured": res["i_resampling"]["aniso"] ** 2,
            "aniso2_subspace_only": aniso2_sub,
            "saturation_ratio": aniso2_sub / res["i_resampling"]["aniso"] ** 2,
            "arithmetic_target_d_over_aniso2": d / res["i_resampling"]["aniso"] ** 2,
            "cos_v1_meanvault": float(abs(vec_M[:, 0] @ mu)),
            "enrichment_top10": [float(x) for x in enrich],
            "lam_M_top10": [float(x) for x in lam_M[:10]],
            "contrib_top10": [float(lam_M[i] * enrich[i]) for i in range(min(10, d))],
        }
        s = res["iii_spectra"]
        print(f"  (iii) tr(M)={s['trace_M']:.4f} d_eff(M)={s['d_eff_M']:.1f} "
              f"k_delta={k_delta:.1f} (target d/aniso^2={s['arithmetic_target_d_over_aniso2']:.1f})")
        print(f"        aniso^2 measured={s['aniso2_measured']:.4f} "
              f"subspace-only={aniso2_sub:.4f} saturation={s['saturation_ratio']:.3f}")
        print(f"        |cos(v1, mean-vault)|={s['cos_v1_meanvault']:.4f}  "
              f"lam1={lam_M[0]:.4f}")
        print("        dir  lam_i     enrich_i (1=isotropic quota)   contrib_i")
        for i in range(5):
            print(f"        {i+1:>3}  {lam_M[i]:.4f}   {enrich[i]:>8.3f}"
                  f"                     {lam_M[i]*enrich[i]:.5f}")
        # contrib_i = lam_i * enrich_i JA carrega o fator d (enrich = d * v^T Sw v), logo a
        # soma dos contribs E a fatia de aniso^2 — multiplicar por d de novo inflava por 384
        # (errata E5 da v4: 1065,88 onde cabe 2,7757; corrigido no re-run B14 2026-08-13).
        cum = float(sum(lam_M[i] * enrich[i] for i in range(min(10, d))))
        print(f"        aniso^2 explained by top-10 dirs of M: {cum:.4f} "
              f"of {s['aniso2_measured']:.4f}")
        res["iii_spectra"]["aniso2_from_top10_dirs"] = cum
        out["instruments"][key] = res

    dest = OUT / "b3_results.json"
    dest.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"\n[out] {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
