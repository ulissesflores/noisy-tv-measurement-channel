#!/usr/bin/env python3
"""Known-answer tests for the harness math and the evidence sanitizer (offline, no engine).

Runs under pytest or as plain python. Everything here is deterministic: the hash
instrument is seeded by construction, the sanitizer fixtures are synthetic (no private
bytes), and the permutation test uses a fixed seed.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
sys.path.insert(0, str(ROOT / "scripts"))

import instance_evidence_spec as spec  # noqa: E402
from embedders import HashEmbedder, cosine  # noqa: E402
from permstats import (mean, perm_pvalue_spearman, percentile, ranks,  # noqa: E402
                       spearman_rho, stdev)
from sanitize_instance_evidence import (parse_eval, parse_headtohead,  # noqa: E402
                                        parse_spark)
from trigger import (coverage, gap_from_coverage, gap_intensity,  # noqa: E402
                     importance_step, one_day_decay_spread)


# ---- instruments -------------------------------------------------------------------

def test_hash_embedder_deterministic_normalized() -> None:
    emb = HashEmbedder(32)
    v1, v2 = emb.embed("same text"), emb.embed("same text")
    assert v1 == v2, "hash embedder must be deterministic"
    assert len(v1) == 32
    assert abs(math.sqrt(sum(x * x for x in v1)) - 1.0) < 1e-9, "must be L2-normalized"
    assert emb.embed("other text") != v1


def test_hash_noise_floor_matches_analytic() -> None:
    """The paper's C1 anchor in miniature: cosine noise sigma ~= 1/sqrt(dim)."""
    texts = [f"synthetic-note-{i}" for i in range(60)]
    for dim, lo, hi in ((32, 0.14, 0.21), (384, 0.040, 0.062)):
        emb = HashEmbedder(dim)
        vecs = [emb.embed(t) for t in texts]
        cos = [cosine(vecs[i], vecs[j])
               for i in range(len(vecs)) for j in range(i + 1, len(vecs))]
        sigma = stdev(cos)
        assert lo < sigma < hi, f"dim={dim}: sigma={sigma:.4f} outside [{lo}, {hi}]"
        assert abs(mean(cos)) < 0.05, f"dim={dim}: mean cosine should be ~0"


# ---- trigger -----------------------------------------------------------------------

def test_trigger_properties() -> None:
    assert gap_intensity(0.0) == 0.0 and gap_intensity(1.0) == 0.0
    assert gap_intensity(0.5) == 1.0
    assert gap_intensity(-0.1) == 0.0 and gap_intensity(1.1) == 0.0
    assert gap_intensity(0.25) == gap_intensity(0.75)  # symmetric inverted-U
    assert gap_from_coverage(0.3) == 0.7
    assert gap_from_coverage(1.5) == 0.0 and gap_from_coverage(-0.5) == 1.0


def test_coverage_topk() -> None:
    q = [1.0, 0.0]
    vault = [[1.0, 0.0], [0.0, 1.0], [math.sqrt(0.5), math.sqrt(0.5)]]
    assert abs(coverage(q, vault, 1) - 1.0) < 1e-9
    expected2 = (1.0 + math.sqrt(0.5)) / 2
    assert abs(coverage(q, vault, 2) - expected2) < 1e-9
    assert coverage(q, vault, 10) >= 0.0  # k larger than vault: uses what exists, clamps


def test_score_signals() -> None:
    assert abs(one_day_decay_spread(0.0) - (1.0 - 0.995 ** 24)) < 1e-12
    assert one_day_decay_spread(24.0) < one_day_decay_spread(0.0)  # spread shrinks with age
    assert importance_step() == 0.1


# ---- stats -------------------------------------------------------------------------

def test_ranks_and_spearman() -> None:
    assert ranks([10.0, 20.0, 30.0]) == [1.0, 2.0, 3.0]
    assert ranks([10.0, 10.0, 30.0]) == [1.5, 1.5, 3.0]
    x = [1.0, 2.0, 3.0, 4.0, 5.0]
    assert abs(spearman_rho(x, [2.0, 4.0, 6.0, 8.0, 10.0]) - 1.0) < 1e-12
    assert abs(spearman_rho(x, [5.0, 4.0, 3.0, 2.0, 1.0]) + 1.0) < 1e-12


def test_permutation_pvalue() -> None:
    x = [float(i) for i in range(12)]
    p_same = perm_pvalue_spearman(x, x, n_perm=999, seed=42)
    assert p_same < 0.01, f"identical rankings must be significant, got p={p_same}"
    y = [float(((i * 7) + 3) % 12) for i in range(12)]  # scrambled
    p_null = perm_pvalue_spearman(x, y, n_perm=999, seed=42)
    assert p_null > 0.05, f"scrambled ranking should not be significant, got p={p_null}"


def test_percentile_interpolation() -> None:
    xs = [1.0, 2.0, 3.0, 4.0]
    assert percentile(xs, 50) == 2.5
    assert percentile(xs, 0) == 1.0 and percentile(xs, 100) == 4.0


# ---- sanitizer + schema (synthetic fixtures only) ----------------------------------

def _valid_headtohead_line() -> str:
    return json.dumps({"modelo": "some-model (EN)", "subdir": "sm", "separacao": 0.1,
                       "vezes_o_decay_dia": 0.9, "discriminacao": 0.8,
                       "ms_por_record": 2.0, "mb": 90, "inputs": ["input_ids"],
                       "output": "last_hidden_state", "cos_relacionado_media": 0.5,
                       "cos_nao_relacionado_media": 0.4})


def _envelope(cls: str, records: list[dict]) -> dict:
    return {"schema_version": spec.SCHEMA_VERSION, "class": cls,
            "source_run": "synthetic_family/20260101T000000Z-1",
            "origin_sha256": "0" * 64, "sanitizer": spec.SANITIZER_NAME,
            "records": records}


def test_headtohead_roundtrip() -> None:
    records, dropped = parse_headtohead([_valid_headtohead_line()] * 2)
    assert len(records) == 2 and dropped == []
    assert spec.validate_envelope(_envelope("headtohead_model_row", records)) == []


def test_unknown_key_fails_closed() -> None:
    raw = json.loads(_valid_headtohead_line())
    raw["surprise_key"] = 1.0
    records, _ = parse_headtohead([json.dumps(raw)])
    errs = spec.validate_envelope(_envelope("headtohead_model_row", records))
    assert any("surprise_key" in e and "unknown key" in e for e in errs), errs


def test_path_value_fails_closed() -> None:
    env = _envelope("spark_engine_meta",
                    [{"engine": "org/model", "endpoint_class": "local",
                      "output_tokens": 10}])
    ok = spec.validate_envelope(env)
    assert ok == [], ok
    env["records"][0]["engine"] = "/home/someone/model"  # same PATH_RE branch, no literal hit for the repo-wide leak grep
    errs = spec.validate_envelope(env)
    assert errs, "an absolute path must never validate"


def test_eval_declared_drops_and_skips() -> None:
    lines = [
        json.dumps({"event": "embedders", "onnx": "a" * 64, "onnx_dim": 384,
                    "hash": "test-hash-v1:384"}),
        json.dumps({"event": "gate_a", "descricao": "livre", "onnx": {}}),
        json.dumps({"event": "verdict", "verdict": "PASS",
                    "checks": {"a2_hash_NAO_vence_controle_negativo": True},
                    "ponto_de_cruzamento_dias": {"onnx_dias": 4.0, "hash_dias": None},
                    "medicao_gate_b": {"onnx_excesso_sobre_a_base": 0.07},
                    "evidence_dir": "/home/x/private", "descricao": "texto livre"}),
    ]
    by_class, dropped, skipped = parse_eval(lines)
    assert skipped == 1
    assert sorted(d.split(": ")[-1] for d in dropped) == ["descricao", "evidence_dir"]
    assert spec.validate_envelope(_envelope("eval_embedders", by_class["eval_embedders"])) == []
    assert spec.validate_envelope(_envelope("eval_verdict", by_class["eval_verdict"])) == []


def test_spark_parser_kat() -> None:
    log = ("== C0 ==\n  motor=example-org/example-model (familia=x)  "
           "endpoint=https://integrate.api.nvidia.com/v1/chat/completions\n"
           "  motor respondeu (50 tokens de saida)\n  ts_mono    : 377269867591458\n")
    rec = parse_spark(log)
    # ts_mono is machine uptime: present in the source, deliberately absent from the export
    assert rec == {"engine": "example-org/example-model", "endpoint_class": "nvidia-nim",
                   "output_tokens": 50}
    assert spec.validate_envelope(_envelope("spark_engine_meta", [rec])) == []


def test_l3_shapes() -> None:
    per_cycle = {"cycle": 1, "cos_deslocamento": 0.02, "gap_intensity": 0.4}
    aggregate = {"n_cycles": 300, "sigma_deslocamento": 0.01,
                 "percentis": {"p5": 0.0, "p25": 0.01, "p50": 0.02, "p75": 0.03, "p95": 0.05}}
    assert spec.validate_record("e1_null_repetition", per_cycle) == []
    assert spec.validate_record("e1_null_repetition", aggregate) == []
    assert spec.validate_record("e1_null_repetition", {"cycle": 1}) != []


def _all() -> list:
    g = globals()
    return [g[n] for n in sorted(g) if n.startswith("test_")]


if __name__ == "__main__":
    for fn in _all():
        fn()
        print(f"[pass] {fn.__name__}")
    print(f"{len(_all())} harness tests passed")
