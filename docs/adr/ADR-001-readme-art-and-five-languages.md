# ADR-001. README art and five-language README drawn from the data, numbers locked by a test outside the seal

- Status: accepted
- Date: 2026-12-22

## Context

The README was a single English file with no picture. Its figures were typed by hand, and the claim that "every number
the paper prints" is regenerated and tested was wider than the repository supports: the two parity *p*-values
(0.028 and 0.889) appear in the paper and the README, but no script or sealed JSON of this repository computes them.
Also, `run_all.py` and the CI run 19 of the 37 tests; the 18 of `tests/test_calibration_numbers.py` run only under pytest.
At the same time `tests/*.py` and `output/*.json` are sealed (`configs/stages.json`), and the published seal and the paper
print hashes, so nothing sealed may change.

## Decision

1. `assets/brand/make_brand.py` draws the banner, four finding cards and a chart in five languages and two themes, and
   writes `assets/brand/facts.json`. It reads every number from `output/calibration.json`,
   `analysis/v3_disjoint_ci.json`, `docs/audit-receipts.md` and the run manifest. The two parity *p*-values are read from
   the sealed paper (`docs/paper/paper-final-en.docx`), the only place they exist, and the README says so.
2. The test that locks the art and the five READMEs lives in `tests_readme/`, not in `tests/`: `tests/*.py` is a sealed
   glob, and a new file there would change the code stage and the chain head. `tests_readme/` is outside every sealed
   glob, and a test in it asserts that for each file added by this change. The CI runs it as a separate step.
3. The seal is not rebuilt: `python3 scripts/verify_chain.py` prints the same chain head before and after.
4. The terminal recordings in `assets/demo/` print the chain head, so they stay outside the seal and are recorded last.
5. The laboratory mark is added to the Author section; its notice is in `NOTICE`.

## Alternatives considered

- Put the test in `tests/` and reseal: rejected, it moves the chain head that the paper and the release print.
- Type the figures in the README: rejected, nothing would stop them from drifting from the sealed data.
- Compute the parity *p*-values in a new sealed script: rejected here, it needs a new seal and a decision on the
  permutation statistic; the paper's value is reproduced independently by a permutation of the 300 per-generation
  coverages, but that script is not part of this change.

## Consequences

- The README numbers can no longer drift from the sealed data without failing a CI step.
- The parity *p*-values remain traceable to the paper only, not to code of this repository; a later release can add the
  script and reseal.
- The 18 calibration tests still run only under pytest, as before; not decided here.
