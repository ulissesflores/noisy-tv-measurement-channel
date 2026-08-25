"""Descriptive stats + Spearman rank correlation + permutation test. Stdlib only.

scipy would carry these, but the replication contract keeps Track 1/2 light and every
number recomputable from first principles (the permutation null is the paper's only
significance machinery — no parametric assumptions on 40-ish probes).
"""
from __future__ import annotations

import math
import random


def mean(xs: list[float]) -> float:
    if not xs:
        raise ValueError("mean of empty list")
    return sum(xs) / len(xs)


def stdev(xs: list[float]) -> float:
    """Sample standard deviation (n-1)."""
    if len(xs) < 2:
        raise ValueError("stdev needs n >= 2")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def percentile(xs: list[float], p: float) -> float:
    """Linear interpolation between closest ranks (numpy default method)."""
    if not xs:
        raise ValueError("percentile of empty list")
    if not 0.0 <= p <= 100.0:
        raise ValueError(f"p out of range: {p}")
    s = sorted(xs)
    if len(s) == 1:
        return s[0]
    idx = (len(s) - 1) * p / 100.0
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return s[lo]
    return s[lo] + (s[hi] - s[lo]) * (idx - lo)


def percentiles_p5_p95(xs: list[float]) -> dict[str, float]:
    return {f"p{p}": percentile(xs, p) for p in (5, 25, 50, 75, 95)}


def ranks(xs: list[float]) -> list[float]:
    """Average ranks (ties share the mean rank), 1-based."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for t in range(i, j + 1):
            out[order[t]] = avg
        i = j + 1
    return out


def _pearson(u: list[float], v: list[float]) -> float:
    mu, mv = mean(u), mean(v)
    du = [x - mu for x in u]
    dv = [x - mv for x in v]
    den = math.sqrt(sum(x * x for x in du) * sum(x * x for x in dv))
    if den == 0.0:
        raise ValueError("constant ranking has no correlation")
    return sum(a * b for a, b in zip(du, dv, strict=True)) / den


def spearman_rho(x: list[float], y: list[float]) -> float:
    if len(x) != len(y):
        raise ValueError(f"length mismatch: {len(x)} vs {len(y)}")
    if len(x) < 3:
        raise ValueError("spearman needs n >= 3")
    return _pearson(ranks(x), ranks(y))


def perm_pvalue_spearman(x: list[float], y: list[float], n_perm: int, seed: int) -> float:
    """Two-sided permutation p-value for |rho| under the null of unrelated rankings.
    Add-one correction keeps the estimate honest at p < 1/n_perm."""
    if n_perm <= 0:
        raise ValueError(f"n_perm must be > 0, got {n_perm}")
    observed = abs(spearman_rho(x, y))
    rng = random.Random(seed)
    ys = list(y)
    hits = 0
    for _ in range(n_perm):
        rng.shuffle(ys)
        if abs(spearman_rho(x, ys)) >= observed:
            hits += 1
    return (hits + 1) / (n_perm + 1)
