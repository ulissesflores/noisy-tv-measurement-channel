#!/usr/bin/env python3
"""Reproducibility guard (stdlib only; pytest or plain python).

Structural invariants that hold from D05a on: the stage recipe is well-formed and seals
run_all.py with the code, NO replication write-target intersects a sealed glob (a
legitimate replication run must never read as tampering), the chain verifies, and every
instance-evidence export passes the schema validator. Number ties activate as the
artifacts land (D05b): output/paper_numbers.json must equal the per-analysis JSONs it
consolidates — the paper's prose is tied to that one file by the lab-side gate.
"""
from __future__ import annotations

import fnmatch
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import instance_evidence_spec as spec  # noqa: E402

# Every path a replication/rederive tool may write. Extend when a tool gains a new
# output; the disjointness test keeps everyone honest.
REPLICATION_WRITE_TARGETS = [
    "env-replicated.json",
    "output/figures-replicated/fig1_noise_floor_vs_signals.png",
    "output/figures-replicated/fig2_e4_trigger_ablation.png",
    "output/figures-replicated/fig3_e1_repetition_null.png",
    "output/rederived/noise_floor.json",
    "output/rederived/e1_null.json",
    "output/rederived/e4_ablation.json",
    "output/rederived/paper_numbers.json",
    "models/pmm-l12/model.onnx",
    "models/pmm-l12/tokenizer.json",
    "analysis/replicated/b3_results.json",
    "analysis/replicated/b3b_results.json",
    "analysis/replicated/b13_results.json",
    "analysis/replicated/v3_scales.json",
    "analysis/replicated/v3_disjoint_ci.json",
]


def load_stages() -> dict:
    return json.loads((ROOT / "configs" / "stages.json").read_text(encoding="utf-8"))


def test_stages_config_valid() -> None:
    cfg = load_stages()
    assert cfg["hash_alg"] == "sha256"
    names = [s["name"] for s in cfg["stages"]]
    assert names[0] == "environment", f"genesis must be the frozen environment, got {names}"
    assert "prereg" in names and "figures" in names, names
    assert names.index("prereg") < names.index("data"), "prereg must be sealed BEFORE data"
    code = next(s for s in cfg["stages"] if s["name"] == "code")
    assert "run_all.py" in code["globs"], "run_all.py must be sealed with the code (SP26)"
    data = next(s for s in cfg["stages"] if s["name"] == "data")
    assert "data/frozen/instance-evidence/*.json" in data["globs"]


def glob_match(path: str, pattern: str) -> bool:
    """Path.glob semantics (the chain's resolver uses root.glob): '*' never crosses '/'."""
    ps, gs = path.split("/"), pattern.split("/")
    if len(ps) != len(gs):
        return False
    return all(fnmatch.fnmatch(p, g) for p, g in zip(ps, gs, strict=True))


def test_replication_targets_disjoint_from_sealed_globs() -> None:
    sealed: list[str] = []
    for st in load_stages()["stages"]:
        sealed.extend([st["path"]] if st["kind"] == "file" else st["globs"])
    for target in REPLICATION_WRITE_TARGETS:
        hits = [g for g in sealed if glob_match(target, g)]
        assert not hits, f"replication target {target!r} intersects sealed glob(s) {hits}"


def test_chain_verifies() -> None:
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verify_chain.py")], cwd=ROOT)
    assert r.returncode == 0, "verify_chain.py must exit 0 (CHAIN INTACT)"


def test_instance_evidence_validates() -> None:
    results = spec.validate_tree(ROOT / "data" / "frozen" / "instance-evidence")
    bad = {p: e for p, e in results.items() if e}
    assert not bad, f"schema violations: {bad}"


def test_paper_numbers_tie_to_analyses() -> None:
    """Active once D05b lands the scores; structural-only before that (printed, not silent)."""
    pn_path = ROOT / "output" / "paper_numbers.json"
    if not pn_path.exists():
        print("[pre-data] output/paper_numbers.json absent — tie check idle until D05b")
        return
    pn = json.loads(pn_path.read_text(encoding="utf-8"))
    nf = json.loads((ROOT / "output" / "noise_floor.json").read_text(encoding="utf-8"))
    e1 = json.loads((ROOT / "output" / "e1_null.json").read_text(encoding="utf-8"))
    e4 = json.loads((ROOT / "output" / "e4_ablation.json").read_text(encoding="utf-8"))

    for row in nf["instruments"]:
        k = f"{row['embedder']}:{row['dim']}"
        assert pn["noise_floor_sigma_by_instrument"][k] == row["sigma_cos_ruido"], k
    assert pn["signals"] == nf["signals"]
    for row in e1["per_instrument"]:
        k = f"{row['embedder']}:{row['dim']}"
        tie = pn["e1_displacement_floor"][k]
        assert tie["median"] == row["percentis"]["p50"], k
        assert tie["sigma"] == row["sigma_deslocamento"], k
    for cond in e4["conditions"]:
        k = f"{cond['embedder']}:{cond['dim']}"
        tie = pn["e4_trigger"]["conditions"][k]
        assert tie["gap_intensity_media"] == cond["gap_intensity_media"], k
        assert tie["separacao_covered_vs_heldout"] == cond["separacao_covered_vs_heldout"], k
    assert pn["e4_trigger"]["rankings"] == e4["rankings"]
    print("[tie] paper_numbers.json == analysis JSONs")


def _all() -> list:
    g = globals()
    return [g[n] for n in sorted(g) if n.startswith("test_")]


if __name__ == "__main__":
    for fn in _all():
        fn()
        print(f"[pass] {fn.__name__}")
    print(f"{len(_all())} reproducibility-guard tests passed")
