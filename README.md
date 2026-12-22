<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-en-dark.svg">
  <img alt="noisy-tv-measurement-channel: Resampling alone moves the retrieval score of a d = 32 hash embedder by 2.211× one day of recency decay." src="assets/brand/banner-en-light.svg" width="100%">
</picture>

**Unbudgeted instrument noise in the intrinsic-motivation instrumentation of LLM agents: the noisy-TV problem, one step before the reward.**

**English** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Italiano](README.it.md) · [עברית](README.he.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22112679.svg)](https://doi.org/10.5281/zenodo.22112679)
[![License: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](requirements.txt)
[![Tests](https://img.shields.io/badge/tests-37_passing-brightgreen.svg)](tests/)
[![Reproducible](https://img.shields.io/badge/provenance-SHA--256%20chain-success.svg)](REPRODUCIBILITY.md)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18556/badge)](https://www.bestpractices.dev/projects/18556)

</div>

> [!IMPORTANT]
> **Finding.** An embedder, a displacement metric and a sampling temperature form an *instrument*, and that instrument
> has a noise floor. Under an identical stimulus, the feature-hashing embedder at *d* = 32 (the configuration of a
> deployed agent) moves the retrieval score term by **0.2507 RMS**: **2.211×** one day of recency decay and
> **2.507×** one importance point. A bare novelty threshold numerically equal to one importance point (θ =
> 0.10) fires on pure resampling in **15.3% and 8.1%** of the pairs of two disjoint partitions (parity *p* =
> 0.028), and even a well-dimensioned semantic encoder spends **0.576** of a day of decay on resampling alone.
> In a convenience sample of 8 public agent-memory codebases, none states its gate in units of its own
> instrument's floor (a "none" bounded by a four-term search).

> [!WARNING]
> **Scope.** One vault of 60 notes, one stimulus, one host. The measurand was fixed in a dated post-data
> amendment, so these numbers are exploratory, not pre-registered.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/cards-en-dark.svg">
  <img alt="2.211× one day of recency decay: the resampling floor of the score term (hash, d=32); 15.3% / 8.1% of pairs fire a 0.10 threshold on pure resampling, in the two disjoint partitions (23/150, 12/149); 0.576 of a day of decay spent on resampling alone by a well-dimensioned semantic encoder (ONNX, d = 384); 0/8 audited agent-memory systems state their gate in units of their own instrument's floor" src="assets/brand/cards-en-light.svg" width="100%">
</picture>

Replication package for the paper *The Noisy TV in the Measurement Channel: Unbudgeted Instrument Noise in the
Intrinsic-Motivation Instrumentation of LLM Agents* (Codex Hash Research Laboratory). The paper ships here as
[PDF](docs/paper/paper-final-en.pdf) and [DOCX](docs/paper/paper-final-en.docx); it exists in English only.

## What this contributes

1. **A framing, a name and a transported protocol.** Noise capture in the *measurement* channel, before any reward
   exists: an LLM agent computes novelty through a sentence embedder over temperature-sampled text, and that instrument
   can fire the trigger by itself. The protocol is the repetition null (hold the stimulus fixed, let only the instrument
   vary, publish the floor, state every threshold in units of it), carried over from metrology, detection limits in
   analytical chemistry and the reliable-change index; none of it is invented here.
2. **A sealed clean-room demonstration and an audit.** Corpus, code, pre-registration, scores and figures are
   hash-chained in a fixed order, with a post-data amendment declared and dated instead of absorbed. Eight public agent-memory systems were read at pinned commits for the gate that governs what is written, retrieved or reflected on (six with a hard-coded constant; two, Letta and Voyager, with no similarity threshold at all); the permalinks are in
   [`docs/audit-receipts.md`](docs/audit-receipts.md).
3. **A calibration tool.** [`code/calibrate.py`](code/calibrate.py) takes an embedder, a vault and a corpus of repeated generations of one stimulus, and emits the floor and the floor in signal units; given `--trigger-threshold`, it also emits the threshold in floor units. It shipped sealed, with its five known defects
   published as a fix queue and then fixed at the dated 2026-08-13 re-seal.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/chart-en-dark.svg">
  <img alt="Floor of the retrieval-score term on pure resampling, in days of recency decay: One day of recency decay (reference) 1.000; Hash embedder, d = 32 (deployed) 2.211; Hash embedder, d = 384 (control) 0.638; Semantic encoder (ONNX), d = 384 0.576" src="assets/brand/chart-en-light.svg" width="100%">
</picture>

## See it work

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img alt="Terminal recording: python3 scripts/verify_chain.py prints CHAIN INTACT, then python3 run_all.py runs the tests, redraws the figures and verifies the chain again" src="assets/demo/verify-light.gif" width="760">
</picture>
</p>

## At a glance

| | |
|---|---|
| Stimulus | one fixed prompt, 300 generations, temperature 0.8, engine `deepseek/deepseek-v4-flash-0731` with the provider pinned; generated once, then frozen |
| Vault | 60 notes; 299 consecutive pairs, or 150 and 149 in the two disjoint partitions |
| Instruments | feature hashing at *d* = 32 (the deployed configuration), feature hashing at *d* = 384 (dimensional control), the ONNX sentence encoder `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` at *d* = 384 |
| Signals | one day of recency decay = 0.1133; one importance point = 0.100; threshold θ = 0.10 |
| Seal | run `20260825T042253Z`, 68 files in 10 stages |
| Tests | 37 (pytest); `run_all.py` runs 19 of them |
| Dependencies | Track 1: standard library and matplotlib; Track 2: numpy, onnxruntime, tokenizers and a 470 MB model download |

## Quick start

```bash
git clone https://github.com/ulissesflores/noisy-tv-measurement-channel.git
cd noisy-tv-measurement-channel
python3 -m pip install -r requirements.txt   # Track 1: matplotlib only
set -o pipefail
python3 run_all.py 2>&1 | grep -E 'INTACT|passed|written'
```

Expected output:

```text
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
14 harness tests passed
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
5 reproducibility-guard tests passed
[figures] 3 written to output/figures-replicated/
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
All replication steps passed (chain verified before AND after).
```

`run_all.py` writes only into targets that the sealed tests declare and assert to be disjoint from every sealed glob
(`output/figures-replicated/` in Track 1; the heavy track and the analysis scripts add `output/rederived/`, `models/` and
`analysis/replicated/`), so a replication can never be mistaken for tampering. It runs
19 of the 37 tests; to run all of them: `python3 -m pip install pytest && python3 -m pytest tests`.
The heavy track (`python3 run_all.py --with-rederive`) is described in [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## Results

| Instrument | Floor of the score term (RMS) | In days of decay | In importance points | Firing rate of θ = 0.10 on the repetition null |
|---|---:|---:|---:|---|
| feature hashing, *d* = 32 (the deployed configuration) | 0.2507 | 2.211 | 2.507 | **15.3% and 8.1%**: the two disjoint partitions (23/150 and 12/149), the primary presentation because the parity test rejects exchangeability (*p* = 0.028); aggregate 11.7% over consecutive pairs (35/299) |
| ONNX sentence encoder, *d* = 384 | 0.0653 | 0.576 | 0.653 | **5.7%** (17/299; parity *p* = 0.889, so the test finds no difference between the two partitions) |
| feature hashing, *d* = 384 (dimensional control) | 0.0723 | 0.638 | 0.723 | **0%** (0/299) |

Every figure in this table, in the pictures and in the Finding is read from
[`output/calibration.json`](output/calibration.json) and
[`analysis/v3_disjoint_ci.json`](analysis/v3_disjoint_ci.json) by
[`assets/brand/make_brand.py`](assets/brand/make_brand.py) and locked by
[`tests_readme/test_brand_numbers.py`](tests_readme/test_brand_numbers.py). The two parity *p*-values are the exception:
no script of this repository computes them; they are printed by the sealed paper (Section 7.1), and the test reads them
from the DOCX. The claim-to-file map of the post-data analysis is [`analysis/README.md`](analysis/README.md). The threshold θ = 0.10 and the audit verdict 0/8 are declared constants, not computed.

The two measurands differ: the floor columns are the RMS change of one query-note cosine; the firing column is the rate at which the change of the *top-4 coverage* (mean of the four highest similarities, clamped to [0, 1]) reaches θ. For feature hashing at *d* = 32 that coverage has its own floor of 0.0647 RMS, so θ = 0.10 is 1.545 coverage floors, not 0.399 score floors.

## What is and is not claimed

**Claimed.** In this vault, with these instruments, under this protocol: the resampling floor of the score term is
measurable, analytically predictable at ‖δ‖/√*d* where the encoder is isotropic (measured/predicted 0.997 and 1.001 for the two hash instruments; the semantic encoder's floor is 1.82× its isotropic prediction), and larger than the signals it is compared against at *d* = 32; a bare
threshold equal to one importance point fires on pure resampling at a rate incompatible with zero; the rankings that triggers receive show only small, non-significant rank correlations across instruments (Spearman ρ from −0.18 to 0.14, permutation *p* ≥ 0.26); and
none of the 8 audited systems states its gate in units of the floor.

**Not claimed.** That a deployed agent is *captured* in closed loop: this measurement makes the hypothesis testable, it
does not demonstrate it. Nothing about embedding anisotropy, hubness or the all-but-the-top lineage is new here; Section
3 of the paper draws that boundary reference by reference. The headline numbers are computed under a **post-data
amendment** to the measurand and are exploratory rather than pre-registered. The audit is a convenience sample, not a
census; its "none" is bounded by four search terms, and LangChain, LlamaIndex and AutoGPT were not swept. One host, one
production embedder, one encoder family, one frozen vault: every interval is conditional on that vault.

**Frozen.** The corpora were generated once, by the engine pinned in the pre-registration's amended engine line, and are
read as bytes: re-deriving calls no API. Raw generated text of the measured instance is never published, only
schema-contracted numeric derivatives, with the SHA-256 of every private original pinned in the run manifest.

## The measured instance

The question came out of a running system: a private autonomous-agent codebase whose production retrieval instrument is a
feature-hashing embedder at *d* = 32, and whose source records a measured cosine noise of σ = 0.177 against 0.108
for one day of decay and 0.100 for one importance point. That instance is **corroboration, not the anchor**: the
clean-room harness in this repository measures 0.1795 for the same instrument family without access to the private
code. The instance contributes sanitized numeric derivatives only
([`data/frozen/instance-evidence/`](data/frozen/instance-evidence/), whitelist fail-closed schema in
[`schema/dataset_schema.md`](schema/dataset_schema.md)), each one cleared by human inspection before sealing. The earlier
public software artifact of that instance is archived at
[10.5281/zenodo.21764607](https://doi.org/10.5281/zenodo.21764607).

## Integrity

```bash
python3 scripts/verify_chain.py   # exit code = number of hash mismatches
```

Published seal: run `20260825T042253Z`, root `53ffd351b13d5203…`, chain head `5c84bcfebad69c49…`; 68 files across 10 stages, each
stage folded into the next, so a single changed byte anywhere moves the head. The mechanism is in
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). The seal does not cover the README files, the art in `assets/` or
`tests_readme/`; those are checked by the test that reads the sealed data, and the CI runs it.

## Layout

```text
docs/paper/              paper-final-en.{pdf,docx}, the paper as published
docs/audit-receipts.md   permalinks and pinned commits of the 8 audited systems
code/                    harness (embedders, trigger, permutation statistics), analyzers, calibrate.py
scripts/                 provenance chain (build, verify), sanitizer, schema spec, figures
analysis/                post-data analysis: verbatim specs, adapted scripts, sealed results
tests/                   37 tests: harness, published numbers, calibration locks (sealed)
tests_readme/            the test that locks the README numbers and art (outside the seal)
assets/brand/            banner, cards and chart in five languages, drawn by make_brand.py
assets/demo/             terminal recordings (outside the seal: they print the seal)
data/PREREGISTRATION.md  pre-registration, sealed before any data stage
data/AMENDMENT-*.md      post-data amendments: superseding, never editing
data/frozen/             the corpora and the sanitized instance derivatives
output/                  scores, calibration and the 3 published figures
runs/<id>/               manifest.json (root, chain head, pip freeze, origin hashes)
LICENSES/                Apache-2.0 (code), CC BY 4.0 (paper, figures), frozen-evidence notice
```

## Contributing, security, license

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md) (report
vulnerabilities privately); translations of the community files are in [`docs/community/`](docs/community/). Code under
[Apache-2.0](LICENSES/Apache-2.0.txt); paper text and figures under [CC BY 4.0](LICENSES/CC-BY-4.0.txt); frozen
model-generated evidence under [its own notice](LICENSES/FROZEN-EVIDENCE.md), never under the CC BY blanket. The
laboratory mark is outside those licences; see [`NOTICE`](NOTICE).

## Author

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores**, Codex Hash Research Laboratory, Codex Hash Ltda., Brazil.

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39.svg)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-blue.svg)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-green.svg)](http://lattes.cnpq.br/6905246706890561)

## Citation

Cite the project's Zenodo DOI, [`10.5281/zenodo.22112679`](https://doi.org/10.5281/zenodo.22112679): the concept
(all-versions) DOI, which always resolves to the latest release.

```bibtex
@software{flores_noisy_tv_measurement_channel,
  author    = {Flores, Carlos Ulisses},
  title     = {The Noisy TV in the Measurement Channel --- replication package},
  year      = {2026},
  publisher = {Codex Hash Research Laboratory},
  doi       = {10.5281/zenodo.22112679},
  url       = {https://github.com/ulissesflores/noisy-tv-measurement-channel}
}
```

Machine-readable metadata: [`CITATION.cff`](CITATION.cff), [`codemeta.json`](codemeta.json),
[`.zenodo.json`](.zenodo.json).

## Anchor references

- Pathak, D., Agrawal, P., Efros, A. A., & Darrell, T. (2017). Curiosity-driven exploration by self-supervised
  prediction. *ICML*, PMLR 70, 2778–2787. <https://proceedings.mlr.press/v70/pathak17a.html>
- Burda, Y., Edwards, H., Pathak, D., Storkey, A., Darrell, T., & Efros, A. A. (2019). Large-scale study of
  curiosity-driven learning. *ICLR*. <https://arxiv.org/abs/1808.04355>
- Welty, C., Paritosh, P., & Aroyo, L. (2019). Metrology for AI: From benchmarks to instruments.
  <https://arxiv.org/abs/1911.01875>
- Joint Committee for Guides in Metrology (2008). *Evaluation of measurement data: Guide to the expression of
  uncertainty in measurement* (JCGM 100:2008).
  <https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf>
- Currie, L. A. (1968). Limits for qualitative detection and quantitative determination: Application to radiochemistry.
  *Analytical Chemistry*, 40(3), 586–593. <https://doi.org/10.1021/ac60259a007>
- Jacobson, N. S., & Truax, P. (1991). Clinical significance: A statistical approach to defining meaningful change in
  psychotherapy research. *Journal of Consulting and Clinical Psychology*, 59(1), 12–19.
  <https://doi.org/10.1037/0022-006X.59.1.12>
- Mu, J., Bhat, S., & Viswanath, P. (2018). All-but-the-top: Simple and effective postprocessing for word
  representations. *ICLR*. <https://arxiv.org/abs/1702.01417>
- Bates, S., Candès, E., Lei, L., Romano, Y., & Sesia, M. (2023). Testing for outliers with conformal p-values. *The Annals
  of Statistics*, 51(1), 149–178. <https://doi.org/10.1214/22AOS2244>
- Haber, S., & Stornetta, W. S. (1991). How to time-stamp a digital document. *Journal of Cryptology*, 3(2), 99–111.
  <https://doi.org/10.1007/BF00196791>
- Laurie, B., Langley, A., & Kasper, E. (2013). *Certificate Transparency* (RFC 6962).
  <https://doi.org/10.17487/RFC6962>
