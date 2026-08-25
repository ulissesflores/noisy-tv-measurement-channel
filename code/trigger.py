"""The intrinsic-motivation trigger under test, and the score-channel signals it competes with.

Clean-room implementation of the trigger CLASS the paper studies (the private instance is
cited by file/line in the paper): coverage = mean top-k cosine of a query against the
vault, gap = 1 - coverage, and an inverted-U intensity 4*g*(1-g) peaking at intermediate
gaps. The score channel mirrors the same class: score = alpha*cos + beta*decay^age_h +
gamma*(importance/10) — so the two signals the noise floor is compared against are
one day of decay (beta*(decay^h - decay^(h+24))) and one importance point (gamma*0.1).
Stdlib only.
"""
from __future__ import annotations

DECAY_BASE_PER_HOUR = 0.995
IMPORTANCE_SCALE = 10.0


def clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else 1.0 if x > 1.0 else x


def coverage(query_vec: list[float], vault_vecs: list[list[float]], k: int) -> float:
    """Mean of the top-k cosines between the query and the vault, clamped to [0, 1]."""
    from embedders import cosine

    if k <= 0:
        raise ValueError(f"k must be > 0, got {k}")
    if not vault_vecs:
        raise ValueError("empty vault has no coverage")
    sims = sorted((cosine(query_vec, v) for v in vault_vecs), reverse=True)
    top = sims[:k]
    return clamp01(sum(top) / len(top))


def gap_from_coverage(cov: float) -> float:
    return clamp01(1.0 - clamp01(cov))


def gap_intensity(gap: float) -> float:
    """Inverted-U: 0 at both extremes, peak 1.0 at gap = 0.5; out of range -> 0."""
    if gap < 0.0 or gap > 1.0:
        return 0.0
    return 4.0 * gap * (1.0 - gap)


def score(cos: float, age_h: float, importance: float,
          alpha: float = 1.0, beta: float = 1.0, gamma: float = 1.0,
          decay_base: float = DECAY_BASE_PER_HOUR) -> float:
    """score = alpha*cos + beta*decay + gamma*(importance/10); decay = decay_base^max(age_h, 0)."""
    if age_h < 0.0:
        age_h = 0.0
    return alpha * cos + beta * decay_base ** age_h + gamma * (importance / IMPORTANCE_SCALE)


def one_day_decay_spread(age_h: float = 0.0, beta: float = 1.0,
                         decay_base: float = DECAY_BASE_PER_HOUR) -> float:
    """How much one full day moves the score's recency term, at a reference age (max at 0)."""
    if age_h < 0.0:
        age_h = 0.0
    return beta * (decay_base ** age_h - decay_base ** (age_h + 24.0))


def importance_step(gamma: float = 1.0) -> float:
    """How much one importance point moves the score."""
    return gamma * (1.0 / IMPORTANCE_SCALE)
