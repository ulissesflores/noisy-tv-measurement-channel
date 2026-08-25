#!/usr/bin/env python3
"""Every calibration/sweep number the paper prints, tied to the sealed JSON (stdlib only).

Two classes of tie live here, and the distinction matters:

  * HEADLINE ties  --- numbers that appear as digits in the paper's prose. If one of these
    drifts, the paper is lying and the build must fail.
  * MODEL ties     --- the anisotropy rows. These are NOT decoration: the analytic law
    E[(d.m)^2] = ||d||^2 / dim is VERIFIED by the hash instruments landing at 1.00 across
    seven dimensions (they are isotropic by construction), and the semantic instrument's
    departure from 1.00 IS the measurement of vault anisotropy. Losing these silently
    would remove the evidence that the model holds, leaving only an assertion.

The amendment (data/AMENDMENT-01.md) is a sealed stage, so a run that quietly drops it
fails the chain, not just a test. What this file adds is that the amendment must still
DESCRIBE the sweeps that exist.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOL = 5e-4  # the paper prints 4 decimals; anything inside this rounds identically

sys.path.insert(0, str(ROOT / "code"))
from calibrate import conformal_threshold, coverage_slack, quantile  # noqa: E402

CAL = json.loads((ROOT / "output" / "calibration.json").read_text(encoding="utf-8"))
SWEEPS = json.loads((ROOT / "output" / "sweeps.json").read_text(encoding="utf-8"))

# --- headline: the three sealed floors, in the CORRECTED measurand (see AMENDMENT-01 §1)
FLOORS = {"hash:32": 0.2507, "hash:384": 0.0723, "onnx:384": 0.0653}
# --- headline: floor in signal units (one day of decay = 0.1133, one importance point = 0.100)
PER_DECAY = {"hash:32": 2.21, "hash:384": 0.64, "onnx:384": 0.58}
# --- model: analytic prediction per dimension, hash instruments (Figure 3)
ANALYTIC_BY_DIM = {16: 0.3566, 32: 0.2515, 64: 0.1774, 128: 0.1254,
                   256: 0.0885, 384: 0.0722, 768: 0.0510}
# --- model: anisotropy. 1.00 for every isotropic instrument; 1.82 for the semantic one.
ANISOTROPY_HASH = 1.00
ANISOTROPY_ONNX = 1.82
# --- headline: temperature does NOT zero the floor, and the two channels diverge
FLOOR_AT_TAU0_ONNX = 0.0443
FLOOR_AT_TAU12_ONNX = 0.0776
# --- headline: top-k averaging protects the non-semantic instrument, not the semantic one
COVERAGE_TOPK = {("hash:32", 1): 0.1038, ("hash:32", 16): 0.0378,
                 ("onnx:384", 1): 0.0562, ("onnx:384", 16): 0.0498}
# --- headline: a plausible bare threshold fires on pure resampling this often
FALSE_TRIGGER_AT_010 = {"hash:32": 0.1171, "hash:384": 0.0000, "onnx:384": 0.0569}
# --- headline: the review's median, kept distinct from the RMS it is often confused with
COVERAGE_MEDIAN_ONNX_K4 = 0.0315
COVERAGE_RMS_ONNX_K4 = 0.0527


def close(a: float, b: float, tol: float = TOL) -> bool:
    """Thin alias for math.isclose on an ABSOLUTE tolerance: the published numbers are
    printed to 4 decimals, so 'equal' means 'rounds to the same digits'."""
    return math.isclose(a, b, rel_tol=0.0, abs_tol=tol)


def test_sealed_floors_match_paper() -> None:
    for key, want in FLOORS.items():
        got = CAL["instruments"][key]["floor_score_term_measured_rms"]
        assert close(got, want), f"{key}: floor {got} != published {want}"


def test_floor_in_signal_units() -> None:
    for key, want in PER_DECAY.items():
        got = CAL["instruments"][key]["floor_in_signal_units"]["per_one_day_decay"]
        assert close(got, want, 5e-3), f"{key}: {got} decay-units != published {want}"


def test_constants_are_the_sealed_ones() -> None:
    """The score constants must be PRINTED, not implied: a metrology paper whose own
    constants are undeclared cannot ask anyone else to declare theirs."""
    c = CAL["constants"]
    assert c["decay_base_per_hour"] == 0.995
    assert c["importance_scale"] == 10.0
    assert c["alpha"] == c["beta"] == c["gamma"] == 1.0
    assert close(c["one_day_decay_spread_at_age0"], 0.1133, 5e-4)
    assert close(c["importance_step"], 0.100)


def test_analytic_law_verified_across_dimensions() -> None:
    """The 1/sqrt(d) law is verified, not postulated: analytic == measured wherever the
    instrument is isotropic by construction."""
    rows = {r["instrument"]: r for r in SWEEPS["dim"]}
    for dim, want in ANALYTIC_BY_DIM.items():
        r = rows[f"hash:{dim}"]
        assert close(r["floor_analytic_isotropic"], want), \
            f"hash:{dim}: analytic {r['floor_analytic_isotropic']} != published {want}"
        assert close(r["anisotropy_factor"], ANISOTROPY_HASH, 2e-2), \
            f"hash:{dim}: anisotropy {r['anisotropy_factor']} left 1.00 — the law's verification"


def test_semantic_anisotropy_is_the_measured_departure() -> None:
    r = {x["instrument"]: x for x in SWEEPS["dim"]}["onnx:384"]
    assert close(r["anisotropy_factor"], ANISOTROPY_ONNX, 5e-3), \
        f"onnx:384 anisotropy {r['anisotropy_factor']} != published {ANISOTROPY_ONNX}"


def test_zero_temperature_does_not_zero_the_floor() -> None:
    """The obvious mitigation ('just set temperature to 0') is falsified by measurement:
    the floor shrinks but stays a sizeable fraction of a real signal."""
    rows = {(r["instrument"], r["temperature"]): r for r in SWEEPS["temperature"]}
    lo = rows[("onnx:384", 0.0)]["floor_measured_rms"]
    hi = rows[("onnx:384", 1.2)]["floor_measured_rms"]
    assert close(lo, FLOOR_AT_TAU0_ONNX), f"tau=0 floor {lo} != published {FLOOR_AT_TAU0_ONNX}"
    assert close(hi, FLOOR_AT_TAU12_ONNX), f"tau=1.2 floor {hi} != published {FLOOR_AT_TAU12_ONNX}"
    assert lo > 0.3 * SWEEPS["constants"]["one_day_decay_spread_at_age0"], \
        "the tau=0 claim only holds while the floor stays a real fraction of a signal"


def test_topk_damping_inverts_between_instruments() -> None:
    rows = {(r["instrument"], r["topk"]): r for r in SWEEPS["topk"]}
    for (key, k), want in COVERAGE_TOPK.items():
        got = rows[(key, k)]["floor_coverage_rms"]
        assert close(got, want), f"{key} k={k}: {got} != published {want}"
    hash_damping = 1 - rows[("hash:32", 16)]["floor_coverage_rms"] / \
        rows[("hash:32", 1)]["floor_coverage_rms"]
    onnx_damping = 1 - rows[("onnx:384", 16)]["floor_coverage_rms"] / \
        rows[("onnx:384", 1)]["floor_coverage_rms"]
    assert hash_damping > 3 * onnx_damping, \
        "the published claim is that averaging protects the non-semantic instrument far more"


def test_false_trigger_rate_of_a_bare_threshold() -> None:
    rows = {r["instrument"]: r for r in SWEEPS["threshold"]}
    for key, want in FALSE_TRIGGER_AT_010.items():
        curve = {round(p["threshold"], 3): p["false_trigger_rate"] for p in rows[key]["curve"]}
        assert close(curve[0.100], want), f"{key}: FTR@0.10 {curve[0.100]} != published {want}"


def test_rms_and_median_coverage_are_not_confused() -> None:
    """0.0315 (median) and 0.0527 (RMS) describe the same distribution and are NOT
    interchangeable; the external review quoted the median. Whichever the paper prints, it
    must print which one it is."""
    r = {(x["instrument"], x["topk"]): x for x in SWEEPS["topk"]}[("onnx:384", 4)]
    assert close(r["floor_coverage_median"], COVERAGE_MEDIAN_ONNX_K4)
    assert close(r["floor_coverage_rms"], COVERAGE_RMS_ONNX_K4)


def test_amendment_declares_every_sweep_that_exists() -> None:
    """A sweep present in the artifacts but absent from the amendment would be an
    unregistered analysis presented without disclosure — the exact defect the external
    review caught in the abstract."""
    text = (ROOT / "data" / "AMENDMENT-01.md").read_text(encoding="utf-8")
    for sweep in ("dim", "temperature", "topk", "vault", "threshold"):
        assert sweep in SWEEPS, f"sweep {sweep} missing from sweeps.json"
    for token in ("dimension", "temperature", "top-k", "vault size", "false-trigger"):
        assert token in text, f"AMENDMENT-01.md does not declare the {token} sweep"
    assert "NOT pre-registered" in text


# ---------------------------------------------------------------- B14 re-seal locks
# The sealed calibration.json is the HISTORICAL construction: consecutive pairing,
# declared. Its headline thresholds must equal the pre-B14 sealed values byte-for-byte:
# the coincidence of the old ceil(q*n)-1 index with the correct ceil((n+1)(1-alpha))-1
# at n=299 is now an explicit test, not an accident.
SEALED_THRESHOLDS = {
    "hash:32": {"0.1": 0.1052457065231508, "0.05": 0.12280385982858102},
    "hash:384": {"0.1": 0.03463834783162664, "0.05": 0.04101931528015186},
    "onnx:384": {"0.1": 0.08769971519791278, "0.05": 0.10758477912668057},
}
# Content control (fix 5) must reproduce the lab's B3 (ii-a) construction exactly:
# held-out probes, distinct topics, n=166; onnx anisotropy 2.6591; verdict negative.
CONTENT_ANISO = {"hash:32": 1.0204, "hash:384": 1.0095, "onnx:384": 2.6591}


def test_sealed_pairing_is_declared_consecutive() -> None:
    """A replicator running the default (disjoint) must be able to see, in the sealed
    JSON itself, that the published floors used the historical consecutive pairing."""
    assert CAL["pairing"] == "consecutive"
    for key in SEALED_THRESHOLDS:
        assert CAL["instruments"][key]["pairing"] == "consecutive"
        assert CAL["instruments"][key]["n_null_pairs"] == 299


def test_conformal_thresholds_equal_the_pre_b14_sealed_values() -> None:
    for key, want in SEALED_THRESHOLDS.items():
        got = CAL["instruments"][key]["threshold_for_false_trigger_rate"]
        assert set(got) == {"0.1", "0.05"}, \
            f"{key}: the retired 1% line must not be emitted (fix 2); got {sorted(got)}"
        for rate, val in want.items():
            assert got[rate] == val, f"{key}@{rate}: {got[rate]} != sealed {val}"


def test_conformal_index_diverges_from_old_index_off_299() -> None:
    """Fix 1 is a real change, not a rename: the old ceil(q*n)-1 and the conformal
    ceil((n+1)(1-alpha))-1 coincide at n=299 for the shipped rates and diverge at
    n=100, alpha=0.05 (v4 CP7, fila B14 item 1)."""
    for n, alpha, must_differ in ((299, 0.10, False), (299, 0.05, False),
                                  (100, 0.05, True)):
        xs = [float(i) for i in range(n)]
        old = quantile(xs, 1.0 - alpha)
        new = conformal_threshold(xs, alpha)
        assert new is not None
        assert (old != new) == must_differ, \
            f"n={n} alpha={alpha}: old={old} new={new} (must_differ={must_differ})"


def test_conformal_threshold_refuses_uncertifiable_rates() -> None:
    """(n+1)(1-alpha) > n means n is too small to certify the rate: the tool must say
    None, never silently clamp to the sample maximum."""
    assert conformal_threshold([1.0, 2.0, 3.0], 0.05) is None
    assert conformal_threshold([float(i) for i in range(18)], 0.05) is None
    # n=19 is the smallest certifiable n at alpha=0.05: ceil(20*0.95) = 19 <= n.
    assert conformal_threshold([float(i) for i in range(19)], 0.05) == 18.0


def test_coverage_slack_matches_ab_reference_table_direction() -> None:
    """The A&B Table 1 anchors (delta=0.1, alpha=0.1: eps 0.1->22, 0.05->102,
    0.01->2491) are the citable spec; the exact Beta-quantile criterion this tool
    computes must certify each tabled n at its tabled eps, and n=299 must sit between
    slack 0.05 and 0.01 exactly as section 9 of the paper states."""
    for eps, n in ((0.1, 22), (0.05, 102), (0.01, 2491)):
        got = coverage_slack(n, 0.1)
        assert got is not None and got <= eps, f"n={n}: slack {got} > tabled eps {eps}"
    s299 = coverage_slack(299, 0.1)
    assert 0.01 < s299 < 0.05, f"n=299 slack {s299} not between 0.01 and 0.05"


def test_coverage_dispersion_windows_of_section_9() -> None:
    """Section 9 prints +-2 s.d. coverage windows: n=1000 -> [0.881; 0.919] and
    n=299 -> [0.865; 0.935] (alpha=0.1). Locked from the Beta(n+1-l, l) moments."""
    for n, lo_want, hi_want in ((1000, 0.881, 0.919), (299, 0.865, 0.935)):
        l = math.floor((n + 1) * 0.1)
        a, b = n + 1 - l, l
        mean_c = a / (a + b)
        sd = math.sqrt(a * b / ((a + b) ** 2 * (a + b + 1)))
        assert abs((mean_c - 2 * sd) - lo_want) < 5e-4
        assert abs((mean_c + 2 * sd) - hi_want) < 5e-4


def test_content_control_reproduces_the_lab_b3_iia() -> None:
    """Fix 5: the shipped control must land on the lab's sealed-corpus values (B3 (ii-a):
    held-out probes, distinct topics) and its verdict must be the paper's own negative
    self-application (sec. 7.2: resampling is the LEAST anisotropic displacement)."""
    for key, want in CONTENT_ANISO.items():
        cc = CAL["instruments"][key]["content_control"]
        assert cc["n_pairs"] == 166, f"{key}: {cc['n_pairs']} pairs != 166"
        assert close(cc["anisotropy_factor"], want, 5e-4), \
            f"{key}: content aniso {cc['anisotropy_factor']} != lab {want}"
        assert cc["resampling_exceeds_content"] is False
        assert "nothing specific" in cc["verdict"]


def test_sweep_corpora_are_sealed_outside_the_prereg_corpora() -> None:
    """The new corpora must live where the pre-registered glob cannot reach them, so that
    'what was sealed before the data' stays mechanically checkable."""
    stages = json.loads((ROOT / "configs" / "stages.json").read_text(encoding="utf-8"))
    by_name = {s["name"]: s for s in stages["stages"]}
    assert by_name["prereg"]["globs"] == ["data/PREREGISTRATION.md"], \
        "the prereg stage must seal the pre-registration and nothing else"
    assert "data/frozen/sweeps/*.jsonl" in by_name["data"]["globs"]
    order = [s["name"] for s in stages["stages"]]
    assert order.index("prereg") < order.index("data") < order.index("amendment"), \
        "fold order is a claim about time: prereg before data, amendment after"
