# Amendment 02 — correction of one provenance claim in Amendment 01

> **Status: post-hoc, disclosed, superseding.** This document corrects **exactly one
> clause** of `data/AMENDMENT-01.md`. Amendment 01 is sealed in the provenance chain, so
> it is never edited in place; the correction enters the record as this superseding
> document, at the 2026-08-13 re-seal. Everything else in Amendment 01 — the measurand
> correction of its §1 and the five declared sweeps of its §2 — stands unchanged.

## The clause being corrected

Amendment 01's preamble states that `data/PREREGISTRATION.md` "stays **byte-identical**
to its sealed v1 (commit `733a666`)". The first half of that sentence — that nothing in
Amendment 01 edits the pre-registration — is true. The byte-identity claim is **false**,
and the run manifests in `runs/` prove it mechanically:

| Pre-registration state | SHA-256 (from `runs/*/sha256sums.txt`) | Size | Sealed in |
|---|---|---|---|
| v1 (commit `733a666`, names a local `qwen2.5:32b` engine) | `87147e2b7864c118437922145f24016fe57d1fcc356a3ecc4069588448b37bf5` | 5,848 B | runs `20260803T022916Z`, `20260803T024054Z` |
| v2 (engine-line amendment; the current file) | `deaa5d2558d59351d826c2513a53d118c2b4cd6b5bcbbf832447e38fd67b640b` | 7,269 B | runs `20260803T030615Z` onward |

## What actually happened, in one paragraph

The pre-registration file carries **exactly one edit** between its sealed states: the
generation-engine line was amended from a local open-weights engine (`qwen2.5:32b`) to
the pinned hosted engine, on operator instruction, with the 170-cycle partial corpus of
the old engine deleted rather than reused. That amendment is declared **inside the
pre-registration itself** (`data/PREREGISTRATION.md`, "Generation engine (amended
2026-08-03, pre-data — no threshold changed)"), which states that every hypothesis,
threshold and *n* is unchanged from v1 and that the thresholds remained blind to results.
Anyone may verify the two sealed states and the transition point against the manifests
listed above.

## Why this matters enough to correct

The credibility of the harness rests on the reader being able to tell, mechanically,
which bytes predate the data. A provenance claim that overstates immutability — even
about an edit that was itself declared and pre-data — is the same defect class this
repository exists to avoid. The correction therefore states the precise fact: **two**
sealed pre-registration states exist, differing in the engine line and its declared
amendment record; hypotheses and thresholds are unchanged between them.

## Scope

- Corrects: the "byte-identical / `733a666`" clause of Amendment 01's preamble.
- Leaves standing: every other sentence of Amendment 01, including its §1 (measurand)
  and §2 (sweeps), and the pre-registration's own amendment record.
- Edits nothing in place: `data/AMENDMENT-01.md` and `data/PREREGISTRATION.md` keep the
  exact bytes sealed by the chain.
