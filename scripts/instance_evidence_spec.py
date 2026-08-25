"""Export schema v1.0 for data/frozen/instance-evidence/ — the executable contract.

Single source shared by the sanitizer (writer), the standalone validator and the tests.
Whitelist-by-key, fail-closed: an unknown key REJECTS the export (never a silent drop);
the only silent-free drops are the per-class `drop_keys`, declared here and logged by the
sanitizer. No free text, no filesystem paths: every string value in every envelope is
swept against PATH_RE. Published summary: schema/dataset_schema.md section 2. Changing
this file after the D05a code seal requires a new schema version in a superseding
release — never an edit. Stdlib only.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

SCHEMA_VERSION = "1.0"
SANITIZER_NAME = "scripts/sanitize_instance_evidence.py"

PATH_RE = re.compile(r'(^|[\s"\'=])/(Users|home|private|var)/')
SOURCE_RUN_RE = re.compile(r"^[a-z0-9_]+/[0-9TZ-]+$")
HEX64_RE = re.compile(r"^[a-f0-9]{64}$")

ENVELOPE_KEYS = {"schema_version", "class", "source_run", "origin_sha256", "sanitizer", "records"}


# ---- field kinds -------------------------------------------------------------------

def _is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def const(want):
    return lambda v: [] if v == want else [f"expected const {want!r}, got {v!r}"]


def enum(*vals):
    return lambda v: [] if v in vals else [f"expected one of {vals}, got {v!r}"]


def string_re(pattern: str):
    rx = re.compile(pattern)
    return lambda v: [] if isinstance(v, str) and rx.fullmatch(v) else \
        [f"string !~ /{pattern}/: {v!r}"]


def number(v):
    return [] if _is_number(v) else [f"expected finite number, got {v!r}"]


def number_or_null(v):
    return [] if v is None or _is_number(v) else [f"expected finite number or null, got {v!r}"]


def integer(v):
    return [] if _is_int(v) else [f"expected integer, got {v!r}"]


def array_of(item_check):
    def check(v):
        if not isinstance(v, list):
            return [f"expected array, got {type(v).__name__}"]
        out = []
        for i, item in enumerate(v):
            out += [f"[{i}] {e}" for e in item_check(item)]
        return out
    return check


def object_map(key_pattern: str, value_check):
    key_rx = re.compile(key_pattern)
    def check(v):
        if not isinstance(v, dict):
            return [f"expected object, got {type(v).__name__}"]
        out = []
        for k, val in v.items():
            if not key_rx.fullmatch(str(k)):
                out.append(f"key !~ /{key_pattern}/: {k!r}")
            out += [f"[{k}] {e}" for e in value_check(val)]
        return out
    return check


def boolean(v):
    return [] if isinstance(v, bool) else [f"expected boolean, got {v!r}"]


# ---- record classes ----------------------------------------------------------------

_NUM_HH = ("separacao", "vezes_o_decay_dia", "discriminacao", "ms_por_record", "mb",
           "cos_relacionado_media", "cos_nao_relacionado_media")

CLASSES: dict[str, dict] = {
    # L2 — historical logs
    "headtohead_model_row": {
        "fields": {"modelo": string_re(r"[A-Za-z0-9 ()._,/-]{1,80}"),
                   "subdir": string_re(r"[a-z0-9-]{1,32}"),
                   **{k: number for k in _NUM_HH},
                   "inputs": array_of(string_re(r"[a-z_]{1,32}")),
                   "output": string_re(r"[a-z_]{1,64}")},
        "drop_keys": set(),
    },
    "eval_embedders": {
        "fields": {"event": const("embedders"),
                   "onnx": string_re(r"[a-f0-9]{64}"),
                   "onnx_dim": integer,
                   "hash": string_re(r"[a-z0-9-]+:[0-9]+")},
        "drop_keys": set(),
    },
    "eval_verdict": {
        "fields": {"event": const("verdict"),
                   "verdict": enum("PASS", "FAIL"),
                   "checks": object_map(r"[A-Za-z0-9_]+", boolean),
                   "ponto_de_cruzamento_dias": object_map(r"[a-z0-9_]+", number_or_null),
                   "medicao_gate_b": object_map(r"[a-z0-9_]+", number)},
        # declared drops (contract: no class for free text / paths — principles 2-3)
        "drop_keys": {"evidence_dir", "descricao"},
    },
    "spark_engine_meta": {
        "fields": {"engine": string_re(r"[a-z0-9.-]+/[a-z0-9.-]+"),
                   "endpoint_class": enum("nvidia-nim", "openrouter", "deepseek-platform", "local"),
                   "output_tokens": integer},
        # ts_mono is the instrument host's monotonic clock (machine uptime): no analyzer
        # consumes it and it is a weak machine correlate -- dropped by declaration, logged.
        "drop_keys": {"ts_mono"},
    },
    "noise_floor_declared": {
        "fields": {"embedder": enum("hash", "onnx"),
                   "dim": integer,
                   "sigma_cos_ruido": number,
                   "sinal_espalhamento_decay_dia": number_or_null,
                   "sinal_ponto_importancia": number_or_null,
                   "fonte": const("recall.py:29-32 (Sec2.5b, medido)")},
        "drop_keys": set(),
    },
    # L3 — new runs (superseding release); shapes fixed NOW so the sealed parser
    # already speaks them (SP26)
    "e1_null_repetition": {
        "shapes": [
            {"cycle": integer, "cos_deslocamento": number, "gap_intensity": number},
            {"n_cycles": integer, "sigma_deslocamento": number,
             "percentis": object_map(r"p(5|25|50|75|95)", number)},
        ],
        "drop_keys": set(),
    },
    "e4_trigger_ablation": {
        "fields": {"embedder": enum("hash", "onnx"),
                   "dim": integer,
                   "n_amostras": integer,
                   "gap_intensity_media": number,
                   "gap_intensity_sigma": number,
                   "ranking_spearman_rho": number,
                   "ranking_p_perm": number},
        "drop_keys": set(),
    },
}


# ---- validators --------------------------------------------------------------------

def _check_fields(fields: dict, record: dict) -> list[str]:
    out = []
    for key in record:
        if key not in fields:
            out.append(f"unknown key {key!r} (whitelist fail-closed)")
    for key, check in fields.items():
        if key not in record:
            out.append(f"missing key {key!r}")
        else:
            out += [f"{key}: {e}" for e in check(record[key])]
    return out


def validate_record(cls: str, record: dict) -> list[str]:
    if cls not in CLASSES:
        return [f"unknown class {cls!r}"]
    if not isinstance(record, dict):
        return [f"record must be an object, got {type(record).__name__}"]
    spec = CLASSES[cls]
    if "fields" in spec:
        return _check_fields(spec["fields"], record)
    # multi-shape class: accept the shape whose required keys match; else report both
    attempts = [(shape, _check_fields(shape, record)) for shape in spec["shapes"]]
    for _, errs in attempts:
        if not errs:
            return []
    best = min(attempts, key=lambda a: len(a[1]))
    return [f"no shape matched (closest: {len(best[1])} issue(s))"] + best[1]


def sweep_paths(obj, where: str = "$") -> list[str]:
    out = []
    if isinstance(obj, str):
        if PATH_RE.search(obj):
            out.append(f"filesystem path leaked at {where}: {obj!r}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            out += sweep_paths(k, f"{where}.{k}(key)")
            out += sweep_paths(v, f"{where}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += sweep_paths(v, f"{where}[{i}]")
    return out


def validate_envelope(obj: dict) -> list[str]:
    out = []
    if not isinstance(obj, dict):
        return [f"envelope must be an object, got {type(obj).__name__}"]
    if set(obj) != ENVELOPE_KEYS:
        out.append(f"envelope keys {sorted(obj)} != {sorted(ENVELOPE_KEYS)}")
        return out
    if obj["schema_version"] != SCHEMA_VERSION:
        out.append(f"schema_version {obj['schema_version']!r} != {SCHEMA_VERSION!r}")
    if not SOURCE_RUN_RE.fullmatch(str(obj["source_run"])):
        out.append(f"source_run !~ {SOURCE_RUN_RE.pattern}: {obj['source_run']!r}")
    if not HEX64_RE.fullmatch(str(obj["origin_sha256"])):
        out.append(f"origin_sha256 is not hex64: {obj['origin_sha256']!r}")
    if obj["sanitizer"] != SANITIZER_NAME:
        out.append(f"sanitizer {obj['sanitizer']!r} != {SANITIZER_NAME!r}")
    if not isinstance(obj["records"], list) or not obj["records"]:
        out.append("records must be a non-empty array")
        return out
    cls = obj["class"]
    for i, rec in enumerate(obj["records"]):
        out += [f"records[{i}]: {e}" for e in validate_record(cls, rec)]
    out += sweep_paths(obj)
    return out


def validate_file(path: Path) -> list[str]:
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return [f"unreadable JSON: {e}"]
    errs = validate_envelope(obj)
    if not errs:
        want_prefix = f"{obj['class']}__"
        if not path.name.startswith(want_prefix):
            errs.append(f"filename {path.name!r} must start with {want_prefix!r}")
    return errs


def validate_tree(directory: Path) -> dict[str, list[str]]:
    """Path -> violations, for every *.json under the export dir."""
    return {str(p): validate_file(p) for p in sorted(directory.glob("*.json"))}
