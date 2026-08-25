#!/usr/bin/env python3
# Repo-shipped copy of the internal lab analysis (B14 re-seal, 2026-08-13).
# Identical numerics; only paths were adapted. Default output goes to
# analysis/replicated/ (NEVER over the sealed JSONs); pass --publish to
# regenerate the sealed copies deliberately at a re-seal.
"""B3b — dois controles GRATUITOS (so corpora ja selados), decorrentes do veredito do B3.

(A) PISO HUB-FREE: quanto do piso do termo de score sobra quando a direcao-hub do acervo
    (v1 de M, que carrega lambda1 da massa) e projetada fora. Da um LIMITE INFERIOR imune a
    objecao "seu corpus e homogeneo".
(B) SENSIBILIDADE do piso a heterogeneidade do vault, com |V|=60 fixo nos tres niveis:
    e1-como-vault (extremo homogeneo, degenerado) < vault selado (12 topicos) <
    vault+held-out (18 topicos). Quantifica a DIRECAO e o TAMANHO da objecao.

Saida via OUT (replicated/ por default; --publish regenera o JSON selado num re-selo).
delta = reamostragem do corpus_e1 selado (o null publicado).
"""
from __future__ import annotations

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
from trigger import importance_step, one_day_decay_spread  # noqa: E402


def floor_of(D: np.ndarray, V: np.ndarray) -> dict:
    """D: (n,d) deslocamentos. V: (|V|,d) memorias unitarias."""
    proj = D @ V.T
    d = D.shape[1]
    measured = float(np.sqrt((proj ** 2).mean()))
    analytic = float(np.sqrt((D * D).sum(axis=1).mean() / d))
    M = (V.T @ V) / len(V)
    lam = np.linalg.eigvalsh(M)[::-1]
    G = V @ V.T
    iu = np.triu_indices(len(V), 1)
    return {"n_vault": len(V), "cos_media_pares": float(G[iu].mean()),
            "lam1": float(lam[0]), "d_eff_M": float(1.0 / (lam ** 2).sum()),
            "floor": measured, "aniso": measured / analytic}


def main() -> int:
    _, e1 = read_frozen_jsonl(REPO / "data/frozen/corpus_e1.jsonl")
    _, vault = read_frozen_jsonl(REPO / "data/frozen/corpus_e4_vault.jsonl")
    _, probes = read_frozen_jsonl(REPO / "data/frozen/corpus_e4_probes.jsonl")
    e1_txt = [r["text"] for r in e1]
    vault_txt = [r["text"] for r in vault]
    held_txt = [r["text"] for r in probes if not r["covered_topic"]]
    decay, imp = one_day_decay_spread(0.0), importance_step()
    print(f"signals: one_day_decay={decay:.6f}  one_importance_point={imp:.6f}")

    out: dict = {"signals": {"one_day_decay": decay, "importance_step": imp}, "instruments": {}}
    roster = build_instruments(require_onnx=True)
    for key in ("hash:32", "onnx:384"):
        emb = roster[key]
        E1 = np.array([emb.embed(t) for t in e1_txt])
        VS = np.array([emb.embed(t) for t in vault_txt])              # selado, 12 topicos
        HP = np.array([emb.embed(t) for t in held_txt])               # 20 held-out, 6 topicos
        D = E1[1:] - E1[:-1]                                          # 299 deslocamentos
        d = D.shape[1]
        res: dict = {}
        print(f"\n=== {key} (dim={d}, n_delta={len(D)}) ===")

        # (A) piso hub-free sobre o vault selado
        M = (VS.T @ VS) / len(VS)
        lam, vec = np.linalg.eigh(M)
        lam, vec = lam[::-1], vec[:, ::-1]
        v1, l1 = vec[:, 0], float(lam[0])
        Mhf = M - l1 * np.outer(v1, v1)
        q_full = float(np.mean(np.einsum("ij,jk,ik->i", D, M, D)))
        q_hf = float(np.mean(np.einsum("ij,jk,ik->i", D, Mhf, D)))
        floor_full, floor_hf = q_full ** 0.5, q_hf ** 0.5
        floor_hf_renorm = (q_hf / (1.0 - l1)) ** 0.5
        res["A_hub_free"] = {
            "lam1": l1, "floor_full": floor_full,
            "floor_non_hub_component": floor_hf,
            "floor_counterfactual_hubfree_vault": floor_hf_renorm,
            "share_of_variance_from_hub": 1.0 - q_hf / q_full,
            "full_per_decay": floor_full / decay, "non_hub_per_decay": floor_hf / decay,
            "counterfactual_per_decay": floor_hf_renorm / decay,
            "full_per_importance": floor_full / imp,
            "counterfactual_per_importance": floor_hf_renorm / imp,
        }
        a = res["A_hub_free"]
        print(f"  (A) piso publicado    {floor_full:.5f}  = {a['full_per_decay']:.3f}x decay")
        print(f"      componente nao-hub {floor_hf:.5f}  = {a['non_hub_per_decay']:.3f}x decay"
              f"   (hub responde por {a['share_of_variance_from_hub']*100:.1f}% da variancia)")
        print(f"      contrafactual hub-free (renorm) {floor_hf_renorm:.5f}"
              f"  = {a['counterfactual_per_decay']:.3f}x decay")

        # (B) sensibilidade a heterogeneidade do vault, |V|=60 fixo
        vaults = {
            "V_homog_e1_60 (extremo degenerado)": E1[::5][:60],
            "V_selado_12topicos_60 (publicado)": VS,
            "V_diverso_18topicos_60": np.vstack([VS[[i for i in range(len(VS)) if i % 3 != 2]], HP]),
        }
        res["B_sensitivity"] = {}
        print("  (B) vault                                 |V| cos_med   lam1  d_eff   piso  /decay  aniso")
        for name, V in vaults.items():
            r = floor_of(D, V)
            r["floor_per_decay"] = r["floor"] / decay
            res["B_sensitivity"][name] = r
            print(f"      {name:<38} {r['n_vault']:>3} {r['cos_media_pares']:>7.4f} "
                  f"{r['lam1']:>6.4f} {r['d_eff_M']:>6.1f} {r['floor']:>6.4f} "
                  f"{r['floor_per_decay']:>6.3f} {r['aniso']:>6.3f}")
        out["instruments"][key] = res

    dest = OUT / "b3b_results.json"
    dest.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"\n[out] {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
