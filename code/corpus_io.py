"""Shared I/O for the analyzers: frozen-corpus reader, instrument roster, output writer.

The roster is the ablation under study: hash-32 (the low-dim non-semantic instrument),
hash-384 (dimension control: same non-semantic mechanism at the semantic model's dim) and
onnx-384 (the semantic instrument). Analyzers write into output/ (sealed at D05b) or
output/rederived/ (replication side, disjoint from every sealed glob) via --rederive.
"""
from __future__ import annotations

import json
from pathlib import Path

from embedders import HashEmbedder, OnnxEmbedder

ROOT = Path(__file__).resolve().parents[1]
ONNX_LOCAL_DIR = "models/pmm-l12"


def read_frozen_jsonl(path: Path) -> tuple[dict, list[dict]]:
    if not path.exists():
        raise SystemExit(f"[missing] {path} — generate it first (code/generate_corpus.py); "
                         "the frozen corpora are sealed evidence, not auto-created")
    with path.open(encoding="utf-8") as f:
        lines = [json.loads(ln) for ln in f if ln.strip()]
    if not lines or "schema_version" not in lines[0]:
        raise SystemExit(f"[corrupt] {path}: first line must be the header object")
    return lines[0], lines[1:]


def build_instruments(require_onnx: bool = True) -> dict[str, object]:
    """Roster keyed by '<embedder>:<dim>'. ONNX is required by default: sealed numbers
    must never silently lose the semantic instrument."""
    roster: dict[str, object] = {"hash:32": HashEmbedder(32), "hash:384": HashEmbedder(384)}
    try:
        roster["onnx:384"] = OnnxEmbedder(ROOT / ONNX_LOCAL_DIR)
    except (FileNotFoundError, ImportError) as e:
        if require_onnx:
            raise SystemExit(f"[missing-instrument] onnx:384 unavailable ({e}); "
                             "run code/fetch_onnx_model.py + pip install -r requirements-full.txt, "
                             "or pass --allow-missing-onnx for a partial (non-sealable) run")
        print(f"[warn] onnx:384 skipped: {e}")
    return roster


def instrument_meta(key: str, emb) -> dict:
    embedder, dim = key.split(":")
    return {"embedder": embedder, "dim": int(dim), "fingerprint": emb.fingerprint}


def out_path(name: str, rederive: bool) -> Path:
    d = ROOT / "output" / "rederived" if rederive else ROOT / "output"
    d.mkdir(parents=True, exist_ok=True)
    return d / name


def write_json(path: Path, obj: dict) -> None:
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[out] {path.relative_to(ROOT)}")
