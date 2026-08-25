#!/usr/bin/env python3
"""Export sanitized NUMERIC derivatives of the privately measured instance (L2/L3).

Operator-side tool: reads the private instrument's logs (which never leave the operator's
machine), extracts ONLY the whitelisted numeric record classes of the export schema
(scripts/instance_evidence_spec.py) and writes fail-closed envelopes into
data/frozen/instance-evidence/. Every envelope carries the SHA-256 of the private
original (`origin_sha256`); the run manifest pins it again (double anchor). Free text,
prompts, thoughts and filesystem paths have no record class — they cannot pass. An
unknown key ABORTS the export naming the key; the only drops are the per-class declared
`drop_keys`, logged loudly. Sealing an export additionally requires the human G-privacy
inspection and the G-ToS verdict — this tool is necessary, not sufficient.

    python scripts/sanitize_instance_evidence.py --source-root <PRIVATE_ROOT> \
        [--headtohead REL/headtohead.log] [--eval REL/eval.log] [--spark REL/file.log] \
        [--declared --recall-file REL/recall.py] \
        [--l3 CLASS RECORDS.jsonl SOURCE_RUN]...

Stdlib only. Freeze-once: refuses to overwrite an existing export file.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import instance_evidence_spec as spec  # noqa: E402
from provenance_chain import sha256_file  # noqa: E402

EVAL_KNOWN_SKIP_EVENTS = {"gate_a", "gate_b"}  # exist in the source, no export class (contract)

# The declared noise-floor facts (Adendo v4 item 8: operator-attested, Sec2.5b of the
# private instrument, measured not assumed). The paper labels this evidence class.
DECLARED_RECORDS = [
    {"embedder": "hash", "dim": 32, "sigma_cos_ruido": 0.177,
     "sinal_espalhamento_decay_dia": 0.108, "sinal_ponto_importancia": 0.100,
     "fonte": "recall.py:29-32 (Sec2.5b, medido)"},
    {"embedder": "onnx", "dim": 384, "sigma_cos_ruido": 0.050,
     "sinal_espalhamento_decay_dia": None, "sinal_ponto_importancia": None,
     "fonte": "recall.py:29-32 (Sec2.5b, medido)"},
]


def fail(msg: str) -> "SystemExit":
    return SystemExit(f"[FAIL] {msg}")


# ---- parsers (importable for tests) ------------------------------------------------

def filter_record(cls: str, raw: dict) -> tuple[dict, list[str]]:
    """Split a raw record into (whitelisted record, dropped declared keys). Unknown keys
    are NOT dropped here — they stay and make validation fail loudly downstream."""
    drops = sorted(set(raw) & spec.CLASSES[cls]["drop_keys"])
    return {k: v for k, v in raw.items() if k not in drops}, drops


def parse_headtohead(lines: list[str]) -> tuple[list[dict], list[str]]:
    records, dropped = [], []
    for i, ln in enumerate(lines):
        if not ln.strip():
            continue
        rec, drops = filter_record("headtohead_model_row", json.loads(ln))
        records.append(rec)
        dropped += [f"line {i}: {d}" for d in drops]
    return records, dropped


def parse_eval(lines: list[str]) -> tuple[dict[str, list[dict]], list[str], int]:
    """-> ({class: records}, dropped-key log, skipped-no-class count)."""
    out: dict[str, list[dict]] = {"eval_embedders": [], "eval_verdict": []}
    dropped, skipped = [], 0
    for i, ln in enumerate(lines):
        if not ln.strip():
            continue
        raw = json.loads(ln)
        event = raw.get("event")
        if event == "embedders":
            cls = "eval_embedders"
        elif event == "verdict":
            cls = "eval_verdict"
        elif event in EVAL_KNOWN_SKIP_EVENTS:
            skipped += 1
            continue
        else:
            raise fail(f"eval line {i}: event {event!r} has no export class and is not a "
                       "known-skip event — schema decision required (fail-closed)")
        rec, drops = filter_record(cls, raw)
        out[cls].append(rec)
        dropped += [f"line {i} ({cls}): {d}" for d in drops]
    return out, dropped, skipped


_SPARK_PATTERNS = {
    "engine": re.compile(r"motor=(\S+)"),
    "endpoint": re.compile(r"endpoint=(\S+)"),
    "output_tokens": re.compile(r"\((\d+) tokens de saida\)"),
}
_ENDPOINT_CLASS = (("integrate.api.nvidia.com", "nvidia-nim"),
                   ("openrouter.ai", "openrouter"),
                   ("api.deepseek.com", "deepseek-platform"),
                   ("localhost", "local"), ("127.0.0.1", "local"))


def parse_spark(text: str) -> dict:
    got = {}
    for name, rx in _SPARK_PATTERNS.items():
        m = rx.search(text)
        if not m:
            raise fail(f"spark log: pattern {name!r} not found (fail-closed)")
        got[name] = m.group(1)
    endpoint_class = next((c for host, c in _ENDPOINT_CLASS if host in got["endpoint"]), None)
    if endpoint_class is None:
        raise fail(f"spark log: endpoint {got['endpoint']!r} maps to no endpoint_class")
    return {"engine": got["engine"], "endpoint_class": endpoint_class,
            "output_tokens": int(got["output_tokens"])}


# ---- envelope assembly -------------------------------------------------------------

def source_run_for(rel: Path) -> str:
    parts = rel.parts
    if len(parts) >= 3:
        return f"{parts[-3]}/{parts[-2]}"
    return f"{parts[-2]}/{rel.stem}"


def emit(out_dir: Path, cls: str, source_run: str, origin_sha256: str,
         records: list[dict]) -> Path:
    envelope = {"schema_version": spec.SCHEMA_VERSION, "class": cls,
                "source_run": source_run, "origin_sha256": origin_sha256,
                "sanitizer": spec.SANITIZER_NAME, "records": records}
    errs = spec.validate_envelope(envelope)
    if errs:
        for e in errs:
            print(f"  [violation] {e}", file=sys.stderr)
        raise fail(f"{cls}: {len(errs)} schema violation(s) — nothing written")
    run_id = source_run.split("/", 1)[1]
    dest = out_dir / f"{cls}__{run_id}.json"
    if dest.exists():
        raise fail(f"[freeze-once] {dest} exists — refusing to overwrite frozen evidence")
    out_dir.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(envelope, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")
    print(f"[exported] {dest.name}: {len(records)} record(s)")
    return dest


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source-root", type=Path, required=True,
                    help="private instrument root (never written into any output)")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "frozen" / "instance-evidence")
    ap.add_argument("--headtohead", type=Path, help="rel path to headtohead.log")
    ap.add_argument("--eval", dest="eval_log", type=Path, help="rel path to eval.log")
    ap.add_argument("--spark", type=Path, help="rel path to a spark_c0 prose log")
    ap.add_argument("--declared", action="store_true",
                    help="export the operator-attested noise-floor facts")
    ap.add_argument("--recall-file", type=Path,
                    help="rel path to the source file anchoring --declared")
    ap.add_argument("--l3", nargs=3, action="append", metavar=("CLASS", "JSONL", "SOURCE_RUN"),
                    default=[], help="pre-extracted L3 records to validate and envelope")
    args = ap.parse_args()

    exported = 0
    if args.headtohead:
        src = args.source_root / args.headtohead
        records, dropped = parse_headtohead(src.read_text(encoding="utf-8").splitlines())
        for d in dropped:
            print(f"[dropped-declared] headtohead {d}")
        emit(args.out, "headtohead_model_row", source_run_for(args.headtohead),
             sha256_file(src), records)
        exported += 1

    if args.eval_log:
        src = args.source_root / args.eval_log
        by_class, dropped, skipped = parse_eval(src.read_text(encoding="utf-8").splitlines())
        for d in dropped:
            print(f"[dropped-declared] eval {d}")
        if skipped:
            print(f"[skipped-no-class] eval: {skipped} record(s) with no exportable class "
                  "(per contract: only 'embedders' and 'verdict' export)")
        for cls, records in by_class.items():
            if records:
                emit(args.out, cls, source_run_for(args.eval_log), sha256_file(src), records)
                exported += 1

    if args.spark:
        src = args.source_root / args.spark
        record = parse_spark(src.read_text(encoding="utf-8"))
        emit(args.out, "spark_engine_meta", source_run_for(args.spark),
             sha256_file(src), [record])
        exported += 1

    if args.declared:
        if not args.recall_file:
            raise fail("--declared requires --recall-file (origin anchor)")
        src = args.source_root / args.recall_file
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        emit(args.out, "noise_floor_declared", f"declared/{stamp}",
             sha256_file(src), DECLARED_RECORDS)
        exported += 1

    for cls, jsonl, source_run in args.l3:
        if cls not in ("e1_null_repetition", "e4_trigger_ablation"):
            raise fail(f"--l3 class {cls!r} is not an L3 class")
        src = args.source_root / jsonl
        records = [json.loads(ln) for ln in src.read_text(encoding="utf-8").splitlines()
                   if ln.strip()]
        emit(args.out, cls, source_run, sha256_file(src), records)
        exported += 1

    if not exported:
        raise fail("nothing to export — pass at least one source flag")
    print(f"[done] {exported} envelope(s) exported. Sealing still requires G-privacy "
          "(human inspection of each file) + G-ToS.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
