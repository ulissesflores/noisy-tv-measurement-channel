# Amendment 01 to the pre-registration — POST-HOC, disclosed

> **Status: this document is NOT pre-registered.** Everything in it was decided **after**
> the sealed corpora existed and after their first analysis was read. It is published for
> the same reason the pre-registration is: so a reader can tell, line by line, which of the
> paper's numbers were committed to blind and which were chosen with results already on the
> table. Nothing here may be cited as pre-registered, and nothing here edits
> `data/PREREGISTRATION.md`, which stays byte-identical to its sealed v1 (commit `733a666`).
>
> Two independent changes, in the order they arose:
> **§1** corrects the *measurand* (which quantity the paper compares against the score
> signals). **§2** declares five *added analyses* that vary parameters the pre-registration
> had fixed.

## §1 — Measurand correction: from displacement to induced score perturbation

### What was pre-registered

The sealed pre-registration tests **displacement** between two generations of one stimulus,
`1 - cos(q1, q2)`, and compares it against the score channel's two signals (one day of
recency decay, 0.1133; one importance point, 0.100).

### What is wrong with it

Displacement is **dimensionally the wrong quantity** for that comparison. The trigger never
reads the angle between two generations; it reads the score term `alpha * cos(q, m)` for
memories `m` in the vault. What competes with decay and importance is therefore how much
each memory's score term MOVED under resampling:

```
cos(q2, m) - cos(q1, m) = (q2 - q1) . m = d . m ,   d = q2 - q1
```

For `m` isotropic on the unit sphere, `E[(d.m)^2] = ||d||^2 / dim`, so the induced
perturbation is smaller than the displacement by roughly `sqrt(dim)`. Reporting the
displacement where the score term belongs **overstates the instrument's noise by that
factor** — for a 384-dimensional instrument, by about 20x.

### What the paper reports instead

`RMS |cos(q2,m) - cos(q1,m)|` over every consecutive null pair and every vault memory, plus
the top-k coverage floor the trigger actually thresholds. Both are computed by
`code/calibrate.py` from the same sealed corpora, with no new data.

### Consequences, stated plainly

- The **displacement numbers in the sealed `output/*.json` are not wrong**, they are simply
  not the quantity that should have been compared to the signals. They remain published.
- **The pre-registered thresholds were blind to the correct quantity.** H1's `sigma < 0.100`
  and H3's `0.10` ratio were written against displacement. This amendment does **not**
  re-run those hypotheses against the corrected measurand and then report them as
  surviving; the corrected numbers are presented as a **demonstration of the protocol**,
  never as a pre-registered test that passed.
- The headline this correction retires is named in the paper: the claim that a well-sized
  semantic instrument "displaces 0.2277, 2.0x the decay spread" — propagated correctly, the
  onnx-384 instrument injects **0.0653 RMS**, i.e. 58% of one day of decay, not 200%. It is
  large; it does not dominate. The `hash:32` case does dominate (0.2507 RMS = 2.21x decay).

### Provenance of the correction

External review, 2026-08-03, on the sealed draft. The reviewer's own analytic estimate
(~0.034) was itself ~1.9x below the measured value, because a real vault is not isotropic —
which is why the anisotropy factor is now a reported quantity rather than an assumption.

## §2 — Added analyses: five parameter sweeps NOT in the pre-registration

### What the pre-registration fixed

§2 of `data/PREREGISTRATION.md` fixes the corpus regime: sampling **temperature 0.8**,
coverage **top-k = 4**, E1 **N = 300**, E4 vault **60 notes**, instruments **hash-32 /
hash-384 / onnx-384**. Those values were chosen to mirror the measured instance, and they
were sealed before any corpus line existed.

### What was added, after seeing results

Every sweep below **varies a parameter the pre-registration had pinned**, and every one was
specified *after* the first analysis was read. They are **exploratory**, they carry **no
pre-registered threshold**, and no hypothesis is adjudicated by them:

| # | Sweep | Varies | Pre-registered value | Data |
|---|---|---|---|---|
| 1 | floor vs dimension | `dim` in {16,32,64,128,256,384,768} | 32 / 384 only | existing corpora (hash instruments are deterministic functions of the same text) |
| 2 | floor vs temperature | `tau` in {0.0,0.3,0.6,0.8,1.0,1.2} | 0.8 | **NEW corpora**, 5 x 300 generations |
| 3 | floor vs top-k | `k` in {1,2,4,8,16} | 4 | existing corpora |
| 4 | floor vs vault size | `\|V\|` in {15,30,60,120} | 60 | existing 60 + **NEW 60-note extension** |
| 5 | false-trigger rate vs threshold | threshold in [0.005, 0.300] | — (no threshold was pre-registered for this) | existing corpora |

### New data generated after unblinding — declared

Sweeps 2 and 4 required generation that did not exist at seal time:

- `data/frozen/sweeps/corpus_e1_tau{0.0,0.3,0.6,1.0,1.2}.jsonl` — 300 generations each,
  same stimulus and engine as the sealed E1, temperature varied.
- `data/frozen/sweeps/corpus_e4_vault_ext060.jsonl` — 60 further vault notes continuing the
  sealed vault's `memory_id` sequence and topic cycling (`m060`..`m119`), so that
  sealed-vault + extension is one homogeneous vault at `|V| = 120` rather than two
  differently-built ones.

These live under `data/frozen/sweeps/`, which the sealed glob `data/frozen/*.jsonl` does
**not** match, and are sealed by their **own** chain stage. The pre-registered corpora are
untouched.

### Why this is disclosed rather than quietly folded in

The external review of 2026-08-03 found that the draft's abstract implied three
pre-registered conditions had been at risk when only one genuinely could have failed. The
correct response to that finding is not to be more careful about wording while adding five
unregistered analyses in silence. Anyone may check the boundary mechanically: what
`data/PREREGISTRATION.md` fixes is pre-registered, what this file adds is not.

### One internal consistency check worth naming

The temperature sweep's `tau = 0.8` row reads the **sealed** E1 corpus, so it must
reproduce the sealed floors exactly — and it does (0.2507 / 0.0723 / 0.0653). A divergence
there would have meant the sweep code and the sealed analyzers disagreed.
