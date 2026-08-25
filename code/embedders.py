"""The two instruments under test: a hash embedder and an ONNX sentence embedder.

Clean-room implementations of the two instrument CLASSES the paper studies (the measured
private instance is cited by file/line in the paper, never copied). The hash embedder maps
text -> sha256-seeded pseudo-random Gaussian vector, L2-normalized: it is deliberately
NON-semantic, so the cosine between any two distinct texts is pure instrument noise with
analytic floor sigma ~= 1/sqrt(dim). The ONNX embedder is the public artifact
sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (dim=384), pinned by SHA-256 in
code/onnx_model_pins.json — the same public model family the measured instance runs.

Hash path: stdlib only (Track 1/2 light). ONNX path: lazy heavy imports (numpy,
onnxruntime, tokenizers) so Track 1 never needs them.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ONNX_PINS_PATH = ROOT / "code" / "onnx_model_pins.json"


def cosine(u: list[float], v: list[float]) -> float:
    if len(u) != len(v):
        raise ValueError(f"dim mismatch: {len(u)} vs {len(v)}")
    dot = sum(a * b for a, b in zip(u, v, strict=True))
    nu = math.sqrt(sum(a * a for a in u))
    nv = math.sqrt(sum(b * b for b in v))
    if nu == 0.0 or nv == 0.0:
        raise ValueError("zero-norm vector has no cosine")
    return dot / (nu * nv)


class HashEmbedder:
    """text -> seeded Gaussian unit vector. Deterministic, offline, non-semantic."""

    def __init__(self, dim: int) -> None:
        if dim <= 0:
            raise ValueError(f"dim must be > 0, got {dim}")
        self.dim = dim

    @property
    def fingerprint(self) -> str:
        return f"pub-hash-v1:{self.dim}"

    def embed(self, text: str) -> list[float]:
        seed = int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:8], "big")
        rng = random.Random(seed)
        v = [rng.gauss(0.0, 1.0) for _ in range(self.dim)]
        n = math.sqrt(sum(x * x for x in v))
        return [x / n for x in v] if n else v


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class OnnxEmbedder:
    """Mean-pooled MiniLM sentence embedder over onnxruntime; artifacts verified against
    the sealed pins before the session loads (a wrong model would silently change every
    number downstream)."""

    def __init__(self, model_dir: Path, max_length: int = 128) -> None:
        import numpy as np  # noqa: F401 — heavy deps only on the ONNX path
        import onnxruntime as ort
        from tokenizers import Tokenizer

        pins = json.loads(ONNX_PINS_PATH.read_text(encoding="utf-8"))
        model_path = model_dir / "model.onnx"
        tok_path = model_dir / "tokenizer.json"
        for path, key in ((model_path, "model_onnx_sha256"), (tok_path, "tokenizer_json_sha256")):
            if not path.exists():
                raise FileNotFoundError(
                    f"{path} missing — run: python code/fetch_onnx_model.py")
            got = sha256_file(path)
            if got != pins[key]:
                raise RuntimeError(f"pin violated for {path.name}: got {got}, pinned {pins[key]}")
        self.dim = int(pins["dim"])
        self.max_length = max_length
        self._model_sha = pins["model_onnx_sha256"]
        self._tok = Tokenizer.from_file(str(tok_path))
        self._tok.enable_truncation(max_length=max_length)
        self._sess = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
        self._input_names = {i.name for i in self._sess.get_inputs()}

    @property
    def fingerprint(self) -> str:
        return f"onnx:{self._model_sha[:16]}:{self.dim}"

    def embed(self, text: str) -> list[float]:
        import numpy as np

        enc = self._tok.encode(text)
        ids = np.array([enc.ids], dtype=np.int64)
        mask = np.array([enc.attention_mask], dtype=np.int64)
        feeds = {"input_ids": ids, "attention_mask": mask}
        if "token_type_ids" in self._input_names:
            feeds["token_type_ids"] = np.zeros_like(ids)
        (hidden,) = self._sess.run(["last_hidden_state"], feeds)
        m = mask[..., None].astype(np.float32)
        pooled = (hidden[0] * m[0]).sum(axis=0) / max(float(m[0].sum()), 1.0)
        n = float(np.linalg.norm(pooled))
        if n == 0.0:
            raise ValueError("zero-norm pooled embedding")
        return (pooled / n).astype(float).tolist()
