# analysis/ — the post-data analysis spec and its diagnostics, sealed

Sections 7.1–7.2 of the paper describe results whose reading was **fixed by branch logic
written before the diagnostics ran** — the paper calls this "pre-specified in the
post-data analysis spec". This tree ships that spec and the code and results it governed,
sealed in their own provenance stage (`postdata_analysis`, folded after the scores and
figures: everything here was decided and run **after** the sealed data and first scores
existed, which is exactly what "post-data" declares).

## Claim → artifact map

| Paper claim (§7.1–7.2, §9) | Spec (branches written first) | Code | Sealed result |
|---|---|---|---|
| "What survives intervention is named by the pre-specified branch … residual δ–m dependence" and "the pre-specified branch with cut ≥ 1.5 fired at 1.6567" | `spec/B13-SPEC-2026-08-03.md` (branches A/B/C, cut ≥ 1.5) | `b13_standardize.py` | `b13_results.json` |
| "A saturation test pre-specified in the same post-data spec was dropped from the claim…" and the content-displacement ordering (1.82 vs 2.66/3.41/3.37) | `spec/B3-SPEC-2026-08-03.md` (branches B-α…δ + saturation test, written above the results marker) | `b3_diagnostic.py` | `b3_results.json` |
| Hub-free floor and vault-heterogeneity control (§7.1 note; Table 5 lineage) | `spec/B3-SPEC-2026-08-03.md` §B3b | `b3b_controls.py` | `b3b_results.json` |
| "Every cell below is emitted by the sealed scale-harmonization script" (Table 6) | — (harmonization, not a branch spec) | `v3_scales.py` | `v3_scales.json` |
| Disjoint-pair recut, envelope-of-two-partitions CIs, parity *p*-values (§7.1, §7.5, §9) | reporting rule fixed in the script header | `v3_disjoint_ci.py` | `v3_disjoint_ci.json` |

## Running

```bash
python analysis/b3_diagnostic.py        # writes analysis/replicated/, never the sealed files
python analysis/v3_disjoint_ci.py       # idem; --publish regenerates the sealed copy (re-seal only)
```

Heavy deps (`requirements-full.txt`: numpy, onnxruntime) are required. Replication output
goes to `analysis/replicated/` — disjoint from every sealed glob, enforced by
`tests/test_paper_numbers.py`. Semantic-instrument numbers may differ in the last decimals
across onnxruntime versions (documented in `REPRODUCIBILITY.md`); hash-instrument numbers
reproduce exactly.

## Honesty notes, stated plainly

- The spec documents are the **internal lab records, verbatim** (PT-BR original, dated
  2026-08-03); shipping them unedited is the point — a translation would be a new
  document, not the artifact whose priority the paper cites. The B3 spec's hard gate
  (reproduce the three sealed anisotropies before any interpretation) and its results
  block sit in the same file, separated by an explicit marker line.
- "Written before running" is **self-attested** by these records and consistent with the
  sealed chain (the diagnostics read corpora sealed under chain head `2b5ad6ee…` and
  reproduce `output/calibration.json` under assert); it is not anchored by an external
  timestamping service — the same evidence class, declared, as the pre-registration
  itself.
- These scripts were adapted from the internal lab only in their paths and output
  locations (banner at the top of each file); their outputs here are numerically equal to
  the internal lab outputs.
