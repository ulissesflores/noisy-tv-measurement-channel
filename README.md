# The Noisy TV in the Measurement Channel

**Unbudgeted instrument noise in the intrinsic-motivation instrumentation of LLM agents —
the noisy-TV problem, one step before the reward.**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22112679.svg)](https://doi.org/10.5281/zenodo.22112679)
[![License: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](requirements.txt)
[![Tests](https://img.shields.io/badge/tests-37%2F37-brightgreen.svg)](tests/)
[![Reproducible](https://img.shields.io/badge/provenance-SHA--256%20chain-success.svg)](REPRODUCIBILITY.md)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18556/badge)](https://www.bestpractices.dev/projects/18556)

> [!IMPORTANT]
> **Finding.** An embedder, a displacement metric and a sampling temperature form an
> *instrument*, and that instrument has a noise floor. Under an identical stimulus, the
> feature-hashing embedder at *d* = 32 used by a deployed agent moves the retrieval score
> term by **0.2507 RMS** — **2.211×** one day of recency decay and **2.507×** one importance
> point. A bare novelty threshold numerically equal to one importance point fires on pure
> resampling at **15.3% / 8.1%** (two disjoint pair partitions, parity *p* = 0.028), and even
> a well-dimensioned semantic encoder spends **0.576** of a day of decay on resampling alone.
> Of eight audited production agent-memory systems, **none** states its gate in units of its
> own instrument's floor.

Replication package for the paper *The Noisy TV in the Measurement Channel: Unbudgeted
Instrument Noise in the Intrinsic-Motivation Instrumentation of LLM Agents*
(Codex Hash Research Laboratory). The paper ships here in
[`docs/paper/`](docs/paper/) as PDF and DOCX.

## What this contributes

1. **A framing and a name** — noise capture in the *measurement* channel, before any reward
   exists. Classical noisy-TV work locates the pathology in the reward channel of an MDP; an
   LLM agent computes novelty through a sentence embedder over temperature-sampled text, and
   that instrument can fire the trigger by itself.
2. **A transported protocol, not an invented one** — the repetition null: hold the stimulus
   fixed, let only the instrument vary, publish the resulting floor, and state every trigger
   threshold in units of it. The lineage is metrology (JCGM 2008), detection limits in
   analytical chemistry (Currie 1968) and the reliable-change index (Jacobson & Truax 1991).
3. **A sealed clean-room demonstration** — corpus, code, pre-registration, scores and figures
   hash-chained in the order `environment -> code -> prereg -> data -> amendment -> scores ->
   figures -> postdata_analysis -> audit -> paper`, with a post-data amendment declared and
   dated rather than absorbed.
4. **An audit of deployed practice** — eight agent-memory systems with novelty or similarity
   gates in production code, each at a pinned commit, with permalinks in
   [`docs/audit-receipts.md`](docs/audit-receipts.md).
5. **A calibration tool** — [`code/calibrate.py`](code/calibrate.py) takes an (embedder,
   vault, stimulus) triple and emits the floor, the floor in signal units and the trigger
   threshold in floor units. Shipped sealed, with its five known defects published as a fix
   queue and then executed at the dated 2026-08-13 re-seal.

## Quick start

```bash
python3 -m pip install -r requirements.txt   # Track 1: matplotlib only
python3 run_all.py                           # verifies the chain, runs the tests,
                                             # re-derives the figures, verifies again
```

`run_all.py` writes only into non-sealed directories (`output/figures-replicated/`,
`analysis/replicated/`, `env-replicated.json`); a legitimate replication can therefore never
be mistaken for tampering. That disjointness is asserted by a test, not by convention.

## Verify the provenance chain

```bash
python3 scripts/verify_chain.py   # exit code = number of hash mismatches
```

Published seal: run `20260825T042253Z`, root `53ffd351b13d5203…`, chain head
`5c84bcfebad69c49…` — 68 files across 10 stages, each stage folded into the next so that a
single changed byte anywhere moves the head. Full mechanism in
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## Results

| Instrument | Floor of the score term (RMS) | In days of decay | In importance points | Firing rate of θ = 0.10 on the repetition null |
|---|---|---|---|---|
| hash, *d* = 32 (the deployed configuration) | 0.2507 | 2.211 | 2.507 | **15.3% and 8.1%** — the two disjoint partitions (23/150 and 12/149), which is the primary presentation because the parity test rejects exchangeability (*p* = 0.028); aggregate 11.7% over 299 consecutive pairs |
| ONNX sentence encoder, *d* = 384 | 0.0653 | 0.576 | 0.653 | **5.7%** (17/299; parity *p* = 0.889, so the single point keeps its licence) |
| hash, *d* = 384 (dimensional control) | 0.0723 | 0.638 | 0.723 | **0%** (0/299) |

Every number the paper prints is regenerated from the sealed corpora by the analyzers in
[`code/`](code/) and consolidated into
[`output/paper_numbers.json`](output/paper_numbers.json) and
[`output/calibration.json`](output/calibration.json);
[`tests/test_paper_numbers.py`](tests/test_paper_numbers.py) and
[`tests/test_calibration_numbers.py`](tests/test_calibration_numbers.py) fail if a published
figure and its sealed source ever diverge. The claim-to-file map for the post-data analysis
is [`analysis/README.md`](analysis/README.md).

## What is and isn't claimed

**Claimed.** In this vault, with these instruments, under this protocol: the resampling floor
of the score term is measurable, analytically predictable at ‖δ‖/√*d*, and larger than the
signals it is compared against at *d* = 32; a bare threshold equal to one importance point
fires on pure resampling at a rate incompatible with zero; the ranking a trigger produces
depends on the instrument rather than on the stimulus; and none of the eight audited systems
budgets for any of it.

**Not claimed.** That a deployed agent is *captured* in closed loop — this measurement makes
that hypothesis testable, it does not demonstrate it. Nothing about embedding anisotropy,
hubness or the all-but-the-top lineage is claimed as new; Section 3 of the paper draws that
boundary reference by reference. The headline numbers are computed under a **post-data
amendment** to the measurand and are exploratory rather than pre-registered; of the
pre-registered break conditions only one arm could break in practice, and it did not. One
host, one production embedder, one encoder family, one frozen 60-note vault: every interval
here is conditional on that vault.

**Frozen.** The corpora were generated once, by the engine pinned in the pre-registration's
amended engine line, and are then read as bytes — re-deriving calls no API. Raw generated
text of the measured instance is never published: only schema-contracted numeric derivatives,
with the SHA-256 of every private original pinned in the run manifest.

## The measured instance

The question came out of a running system. *daimon* is a private autonomous-agent codebase
whose production retrieval instrument is a feature-hashing embedder at *d* = 32; its source
records a measured cosine noise of σ = 0.177 against 0.108 for one day of decay and 0.100 for
one importance point, at internal commit `490e70fe`, tag `paper-noisy-tv-anchor-v1`. That
instance is **corroboration, not the anchor**: the anchor is the clean-room harness in this
repository, which measures 0.1795 for the same instrument family without access to the
private code. The instance contributes sanitized numeric derivatives only
([`data/frozen/instance-evidence/`](data/frozen/instance-evidence/), whitelist fail-closed
schema in [`schema/dataset_schema.md`](schema/dataset_schema.md)), each one cleared by human
inspection before sealing. The earlier public software artifact of that instance is archived
at [10.5281/zenodo.21764607](https://doi.org/10.5281/zenodo.21764607).

## Layout

```
docs/paper/          paper-final-en.{pdf,docx} — the paper as published
docs/audit-receipts.md   permalinks + pinned commits for the eight audited systems
code/                harness (embedders, trigger, permutation stats), analyzers, calibrate.py
scripts/             provenance chain (build/verify), sanitizer, schema spec, figures
analysis/            post-data analysis: verbatim specs + adapted scripts + sealed results
tests/               37 invariants (harness, published numbers, calibration locks)
data/PREREGISTRATION.md  pre-registration, sealed before any data stage
data/AMENDMENT-*.md  post-data amendments, superseding and never editing
data/frozen/         the corpora and the sanitized instance derivatives
output/              scores, calibration, tables and the three published figures
runs/<id>/           manifest.json (root, chain head, pip freeze, origin hashes)
schema/              manifest and dataset schemas
LICENSES/            Apache-2.0 (code) + CC BY 4.0 (paper, figures) + frozen-evidence notice
```

## Citation

Cite the project's Zenodo DOI — [`10.5281/zenodo.22112679`](https://doi.org/10.5281/zenodo.22112679), the concept
(all-versions) DOI that always resolves to the latest release:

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

## License

- Code: Apache-2.0 ([`LICENSE`](LICENSE), [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt))
- Paper text and figures: CC BY 4.0 ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt))
- Frozen model-generated evidence: its own notice
  ([`LICENSES/FROZEN-EVIDENCE.md`](LICENSES/FROZEN-EVIDENCE.md)) — never under the CC BY blanket

## Author

Carlos Ulisses Flores — Codex Hash Research Laboratory, Codex Hash Ltda., Brazil.

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39.svg)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-blue.svg)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-green.svg)](http://lattes.cnpq.br/6905246706890561)
