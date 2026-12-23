# Data schema (data/frozen/)

Two frozen families, sealed by the `data` stage of the provenance chain
(`configs/stages.json`); the run manifest pins every file hash.

## 1. Local-harness corpus and generations (`data/frozen/*.json[l]`)

Produced by the sealed generation script (hosted engine; the corpus was generated once and then
frozen; engine id, version and sampling parameters are declared in
`data/PREREGISTRATION.md` and in the file headers). Exact per-file schemas are
documented in the header object of each file (`schema_version`, `generator`,
`params`, `records`).

## 2. Sanitized numeric derivatives of the privately measured instance (`data/frozen/instance-evidence/*.json`)

Format contract: export schema v1.0 (this section is its published summary; the
sealed validator in `scripts/` enforces it mechanically) — envelope with
`schema_version`, `class`, `source_run`, `origin_sha256` (SHA-256 of the private
original), `records`. Whitelist-by-key, fail-closed; no free text, no filesystem
paths; keys verbatim from the instrument (PT) with the EN data dictionary published
alongside. The private originals never leave the operator's machine; `origin_sha256`
in each envelope plus the pinned hash in the run manifest let the operator prove
non-tampering of the derivation trail.

Record classes: `headtohead_model_row`, `eval_embedders`, `eval_verdict`,
`spark_engine_meta`, `noise_floor_declared` (L2, historical) and
`e1_null_repetition`, `e4_trigger_ablation` (L3, superseding release).
