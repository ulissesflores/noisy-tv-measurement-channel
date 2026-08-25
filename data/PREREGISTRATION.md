# Pre-registration — The Noisy TV in the Measurement Channel

Sealed **before any data stage populates** (chain order `environment -> code -> prereg ->
data`; the run manifest pins this file's SHA-256, and the dated git commit that
introduces it precedes the first generation run). The apparatus these thresholds bind to
is the ALREADY-SEALED code stage (chain head `400ac697bd9f9dce…`, run
`runs/20260803T012406Z`): no analyzer changes after the fact. Two families, partitioned
to prevent cherry-picking; every break condition states the numeric threshold that,
if measured, kills the corresponding claim.

## 1. Claim -> family map (no cross-family rescue)

| Claim | Family | Evidence class |
|---|---|---|
| C1 — the measurement channel carries an irreducible noise floor that can dominate the motivational signal | **Harness** (synthetic, fully auditable here) | reproducible derivation |
| C2 — in the measured instance the floor exceeds both score signals | **Instance** (declared facts + superseding-release runs) | operator-attested frozen evidence |
| C3 — without a repetition null, stimulus-to-displacement attribution is confounded | **Both** (E1 in each family) | as above, per family |

A break in one family is reported for that family's claim; it is NEVER compensated by the
other family.

## 2. Harness family (executable by the sealed analyzers)

**Apparatus:** `code/generate_corpus.py` (generation, operator-side) -> frozen corpora ->
`code/analyze_noise_floor.py`, `code/analyze_e1_null.py`, `code/analyze_e4_ablation.py`
(k = 4) -> `output/*.json`.

**Corpus regime (mirrors the measured instance where it matters):** instruments hash-32 /
hash-384 / onnx-384 (`onnx_model_pins.json` — same public artifact family the instance
runs; dims 32 and 384 mirror the instance's production and floor-inverting dims);
sampling temperature **0.8** (the instance's production value); coverage top-k = **4**
(the instance's hot-slot retrieval width); E1 N = **300** cycles, identical stimulus;
E4 vault = **60** notes over 12 topics, probes = **40** (20 covered-topic / 20 held-out).

**Generation engine (amended 2026-08-03, pre-data — no threshold changed):**
`deepseek/deepseek-v4-flash-0731` routed through OpenRouter with the **upstream provider
pinned to DeepSeek's own endpoint** (`provider.only` + `allow_fallbacks:false`, asserted
per call against the provider the response reports; a mismatch aborts the run). Pin in
`code/engine_pin.json`. *Amendment record:* the sealed v1 of this file named a local
open-weights engine (`qwen2.5:32b`); it was replaced on operator instruction before any
corpus line was generated — the 32B partial (170 cycles) was DELETED, not reused, since a
mixed-generator corpus is not a corpus. **Every hypothesis, threshold and n in this
document is unchanged from the sealed v1** (commit `733a666`, chain head `2b5adda3…`) —
the thresholds remain blind to results.

*Declared limitation of a hosted engine:* the parameters behind a hosted snapshot cannot
be hashed from here, so the reproducibility floor is the dated snapshot id (`0731`) plus
the frozen corpus itself, whose bytes ARE sealed by the provenance chain. A replicator
re-derives every number from those bytes; re-generating identical text is neither claimed
nor possible (temperature sampling is the phenomenon).

*Corpus sanity check (declared before the run):* after generation, the onnx-384
`cos_media` over unrelated pairs in `noise_floor.json` is compared against the
hand-written baseline measured at instrument setup (related 0.605 / unrelated 0.090). A
generator producing homogeneous text would compress cross-topic spread and bias B-H3
**toward** the thesis; this check surfaces that instead of hiding it.

**Hypotheses and break conditions (thresholds fixed blind to any run):**

- **H1 (C1).** The hash-32 noise floor dominates both score signals. *Analytic prior,
  disclosed:* sigma ~= 1/sqrt(32) = 0.177 by construction. **Break B-H1:** measured
  `sigma_cos_ruido` (hash:32, `noise_floor.json`) **< 0.100** — i.e. below one importance
  point (0.100) and below one day of decay (0.1134): the floor does not dominate, C1's
  harness anchor fails.
- **H2 (C1, trigger level — F1 break condition (b)).** Changing the instrument reorders
  what the trigger prioritizes. **Break B-H2:** probe rankings by `gap_intensity` under
  hash:32 vs onnx:384 are statistically INDISTINGUISHABLE — Spearman
  `ranking_spearman_rho >= 0.80` with `ranking_p_perm < 0.05` (`e4_ablation.json`): the
  trigger survives the instrument swap, the ablation refutes instrument-dependence.
  *Pre-stated auxiliary (interpretive, not a break):* hash:32 topic separation
  `|separacao_covered_vs_heldout| < 0.05` (a noise instrument is topic-blind) while
  onnx:384 separation > 0.05.
- **H3 (C3 — F1 break condition (c)).** The repetition-null floor is NOT negligible
  relative to stimulus effects. **Break B-H3:** for BOTH instruments,
  `p50` of same-stimulus displacement (`e1_null.json`) **< 0.10 x** the cross-topic
  displacement `(1 - cos_media)` of unrelated pairs (`noise_floor.json`, same
  instrument): then the confound C3 alleges is negligible in practice and C3 falls.
  *Analytic prior, disclosed:* for hash-32 the ratio is ~1 by construction; the live
  question is onnx-384.

## 3. Instance family (daimon — E1 never run, E4 at the trigger level)

**Declared facts (NOT hypotheses; operator-attested, exported as
`noise_floor_declared`):** hash-32 sigma = 0.177 vs one-day decay spread 0.108 and one
importance point 0.100; onnx-384 sigma = 0.050 (source: `recall.py:29-32`, Sec2.5b,
measured).

**Pre-registered runs (this release ships the protocol; results land in a superseding
release — the v1 DOI timestamps that these thresholds PRECEDE those runs):**

- **D-E4 (C2, trigger level):** same vault, >= 40 probe drafts, trigger computed under
  hash-32 vs onnx-384 in the instance. **Break B-D4:** `ranking_spearman_rho >= 0.80`
  with `ranking_p_perm < 0.05` (same permutation plan as the harness).
- **D-E1 (C3):** N >= 300 cycles under an identical stimulus at temperature 0.8.
  **Break B-D1:** `p50` same-stimulus displacement under onnx-384 **< 0.10 x** the median
  unrelated-pair displacement measured in the instance's vault.
- **Engine/endpoint for these runs (G-ToS decision 3):** DeepSeek platform API (output
  rights assigned) or self-hosted NIM — recorded here when the runs execute; the
  historical NIM-trial path is NOT reused for publishable outputs. Instance code version:
  pinned by the internal tag requested in `G-TAG-REQUEST.md` (hash recorded in the
  superseding release's manifest). Export format: classes `e1_null_repetition` /
  `e4_trigger_ablation` of the sealed schema v1.0 only.

## 4. Statistical plan

Permutation test on |Spearman rho|, `n_perm = 10000`, `seed = 20260802`, two-sided,
alpha = 0.05, add-one correction (sealed implementation: `code/permstats.py`). No
parametric assumptions; percentiles by linear interpolation.

## 5. Declared not run

**E3** (learnable-vs-irreducible A/B corpus): designed, not executed in any release yet.
**E2/E5:** blocked upstream (out of scope, see the paper's limitations). Their absence is
reported as such — no claim draws on them.
