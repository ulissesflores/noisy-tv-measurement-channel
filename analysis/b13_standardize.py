#!/usr/bin/env python3
# Repo-shipped copy of the internal lab analysis (B14 re-seal, 2026-08-13).
# Identical numerics; only paths were adapted. Default output goes to
# analysis/replicated/ (NEVER over the sealed JSONs); pass --publish to
# regenerate the sealed copies deliberately at a re-seal.
"""B13 diagnostic (output via OUT: replicated/ by default, --publish at a re-seal).

Does the rogue-dimension / all-but-the-top remedy explain the 1.82 anisotropy factor?
Spec + decision branches were written BEFORE this ran:
analysis/spec/B13-SPEC-2026-08-03.md ("Spec do B13").
"""
import json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = HERE if "--publish" in sys.argv else HERE / "replicated"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(REPO / "code"))
from corpus_io import read_frozen_jsonl          # noqa: E402
from corpus_io import build_instruments          # noqa: E402
import numpy as np                                # noqa: E402

emb = build_instruments(require_onnx=True)["onnx:384"]
_, vault = read_frozen_jsonl(REPO / "data" / "frozen" / "corpus_e4_vault.jsonl")
_, cycles = read_frozen_jsonl(REPO / "data" / "frozen" / "corpus_e1.jsonl")
Q = np.array([emb.embed(r["text"]) for r in cycles], dtype=np.float64)
M = np.array([emb.embed(r["text"]) for r in vault], dtype=np.float64)
print(f"n_null={len(Q)}  n_vault={len(M)}  dim={Q.shape[1]}")


def unit(X):
    return X / np.linalg.norm(X, axis=1, keepdims=True)


def floor_and_factor(Qr, Mr, label):
    """RMS |cos(q,m) - cos(q',m)| over consecutive null pairs x every memory,
    against the isotropic prediction rms(||delta||)/sqrt(d) in the SAME space."""
    Qn, Mn = unit(Qr), unit(Mr)
    d = Qn.shape[1]
    C = Qn @ Mn.T                       # (n_null, n_vault) cosines
    D = C[1:] - C[:-1]                  # consecutive resampling pairs
    measured = math.sqrt(float((D ** 2).mean()))
    delta = Qn[1:] - Qn[:-1]
    rms_norm = math.sqrt(float((delta ** 2).sum(axis=1).mean()))
    analytic = rms_norm / math.sqrt(d)
    # 5 casas no fator: D=1 e D=3 empatam em 1,657 a tres casas — o plato tem de ser
    # visivel na saida, senao parece bug de branch (achado do gate B, 2026-08-10).
    print(f"{label:<34} floor={measured:.4f}  analytic={analytic:.4f}  "
          f"factor={measured/analytic:.5f}  ||delta||={rms_norm:.4f}")
    return measured, analytic, measured / analytic


def all_but_the_top(Qr, Mr, D_top):
    """Mu, Bhat & Viswanath (arXiv:1702.01417): remove the common mean vector and the
    top-D dominating directions. Mean and PCA estimated on the VAULT (what the system has)."""
    mu = Mr.mean(axis=0)
    Qc, Mc = Qr - mu, Mr - mu
    if D_top > 0:
        # principal directions of the centred vault
        _, _, Vt = np.linalg.svd(Mc, full_matrices=False)
        U = Vt[:D_top]                                  # (D_top, dim)
        Qc = Qc - (Qc @ U.T) @ U
        Mc = Mc - (Mc @ U.T) @ U
    return Qc, Mc


def standardize(Qr, Mr):
    """Timkey & van Schijndel (arXiv:2109.04404): per-dimension z-score, stats from the vault."""
    mu, sd = Mr.mean(axis=0), Mr.std(axis=0)
    sd = np.where(sd == 0.0, 1.0, sd)
    return (Qr - mu) / sd, (Mr - mu) / sd


rows = {}
rows["raw"] = floor_and_factor(Q, M, "(0) raw cosine")
for D_top in (1, 3):
    rows[f"abtt_D{D_top}"] = floor_and_factor(*all_but_the_top(Q, M, D_top),
                                              f"({'i' if D_top==1 else 'ii'}) all-but-the-top D={D_top}")
rows["standardized"] = floor_and_factor(*standardize(Q, M), "(iii) standardization (z-score)")

# how much of the vault's second moment sits in the mean direction (the hub)
Mn = unit(M)
G = (Mn.T @ Mn) / len(Mn)
w, V = np.linalg.eigh(G)
lam1, v1 = float(w[-1]), V[:, -1]
mean_dir = Mn.mean(axis=0)
mean_dir /= np.linalg.norm(mean_dir)
print(f"\nlambda1={lam1:.4f} of tr(M)={float(np.trace(G)):.4f}   "
      f"|cos(v1, vault mean)|={abs(float(v1 @ mean_dir)):.4f}")

out = {k: {"floor": v[0], "analytic": v[1], "factor": v[2]} for k, v in rows.items()}
out["lambda1"] = lam1
out["cos_v1_mean"] = abs(float(v1 @ mean_dir))
(OUT / "b13_results.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"\nwrote {OUT / 'b13_results.json'}")
