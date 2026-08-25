# Frozen evidence — licence notice (NOT under the CC BY blanket)

Two families of frozen data in this package are **not** covered by the CC BY 4.0 licence
that applies to the paper text and figures, and **not** by the Apache-2.0 licence that
applies to the code. Each is described below with the terms that actually govern it. The
distinction is deliberate: the operator cannot grant rights over text they did not author.

## 1. `data/frozen/corpus_*.jsonl` — model-generated text

Generated with `deepseek/deepseek-v4-flash-0731`, routed through OpenRouter with the
**upstream provider pinned to DeepSeek's own endpoint** (`code/engine_pin.json`;
`code/generate_corpus.py` aborts the run if any other provider serves a call).

Governing terms: the DeepSeek Open Platform Terms of Service (release 2026-04-22), §4.2 of
which assigns to the user any rights DeepSeek may hold in generated output, with academic
research named expressly. Snapshot of the terms as read on 2026-08-02 is retained by the
authors.

- **Disclosure:** this text is AI-generated (DeepSeek Terms of Use §3.1 labelling condition).
- **Use in this package:** the corpus is measured, not asserted — no claim in the paper
  depends on the propositional content of any generated sentence.
- **Trade marks:** "DeepSeek", "NVIDIA" and "OpenRouter" appear in **nominative use only**
  (identifying the engine and route). No endorsement is implied or claimed, and no logo is
  reproduced.
- **Redistribution:** downstream users take this text under the same DeepSeek terms, not
  under CC BY 4.0.

## 2. `data/frozen/instance-evidence/*.json` — sanitized numeric derivatives

Numeric derivatives of logs produced by a **private** autonomous-agent testbed belonging to
the author. The private originals are not distributed; each envelope carries the SHA-256 of
its original, repeated in the run manifest, so the derivation trail is auditable without
the source.

- Rights in these **numeric measurements** are the author's and are released under
  **CC BY 4.0**, like the rest of the paper's data.
- The `spark_engine_meta` class records engine metadata for generations produced through the
  NVIDIA NIM trial endpoint. Only **numeric and enumerated metadata** are published; the raw
  generated text produced through that endpoint is **not** distributed, consistent with the
  NVIDIA API Trial Terms of Service, which confine distribution of Generated Content.
- No third-party text, prompt, or model output in natural-language form appears in this
  family — the export schema (`scripts/instance_evidence_spec.py`) has no record class that
  could carry one, and the sanitizer fails closed on any unknown key.

## Summary

| Path | Licence / terms |
|---|---|
| `code/`, `scripts/`, `tests/`, `run_all.py` | Apache-2.0 (`../LICENSE`) |
| Paper text, figures, numeric results | CC BY 4.0 (`CC-BY-4.0.txt`) |
| `data/frozen/corpus_*.jsonl` | DeepSeek Open Platform ToS §4.2 (this notice, §1) |
| `data/frozen/instance-evidence/*.json` | CC BY 4.0, with the NIM constraint in §2 |
