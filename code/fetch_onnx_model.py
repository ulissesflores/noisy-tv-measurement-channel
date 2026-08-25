#!/usr/bin/env python3
"""Fetch the pinned public ONNX embedder into models/ (outside every sealed glob).

Setup-side tool (Track 2 / generation side): downloads model.onnx + tokenizer.json for
the dim=384 instrument and verifies the SHA-256 pins in code/onnx_model_pins.json.
A hash mismatch deletes the download and fails — a silently different model would move
every downstream number. Stdlib only.

    python code/fetch_onnx_model.py
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from embedders import sha256_file  # noqa: E402

PINS = json.loads((HERE / "onnx_model_pins.json").read_text(encoding="utf-8"))


def fetch(url: str, dest: Path, want_sha256: str) -> None:
    if dest.exists():
        got = sha256_file(dest)
        if got == want_sha256:
            print(f"[ok] {dest.relative_to(ROOT)} already present, pin verified")
            return
        raise RuntimeError(f"{dest} exists with WRONG hash {got} (pinned {want_sha256}) — "
                           "remove it manually before refetching")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    print(f"[fetch] {url}")
    with urllib.request.urlopen(url) as r, tmp.open("wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    got = sha256_file(tmp)
    if got != want_sha256:
        tmp.unlink()
        raise RuntimeError(f"pin violated for {dest.name}: got {got}, pinned {want_sha256}")
    tmp.rename(dest)
    print(f"[ok] {dest.relative_to(ROOT)} sha256={got}")


def main() -> int:
    local = ROOT / PINS["local_dir"]
    fetch(PINS["model_onnx_url"], local / "model.onnx", PINS["model_onnx_sha256"])
    fetch(PINS["tokenizer_json_url"], local / "tokenizer.json", PINS["tokenizer_json_sha256"])
    print(f"[done] instrument ready in {local.relative_to(ROOT)} (dim={PINS['dim']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
