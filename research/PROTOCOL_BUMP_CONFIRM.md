# Protocol: independent confirmation of learned bump reduction (C0 brain, evaluation seeds 0-9)
Pre-registered 2026-11-28, BEFORE the runner exists and before any run. Approved by the owner on 2026-11-28.
Frozen at commit time: nothing below changes after the run starts.

## Claim under test (narrow, stated plainly)
"In the C0 maze, the dopamine-gated STDP agent (`exd_intero`) makes fewer wall bumps per 1000 steps than its frozen
twin (`exd_frozen`: same wiring, same noise, plasticity off)."
- This tests only that this STDP + dopamine system lowers the wall-bump count.
- It is **not** called general "learning from pain", foraging, or any evidence about consciousness.
- H2 (`PROTOCOL_INNATE_PRIOR.md`) waits until this is done.

## Where the claim comes from (tuning seeds 100-109, already reported)
- `RESULTS_MAZE_SIGNAL.md` section 4: learn < frozen on 10/10 tuning seeds in each of C0, C3, C5, C6 and C7.
  - C0 means: 124 vs 151 bumps/1k.
  - The effect vanishes when the bump dip is absent (C1, C2, C4).
- Read from `results/maze_signal/20261127-190722-C0` while writing this protocol (tuning data only):
  - forward-action share: learn 0.148-0.188 vs frozen 0.198-0.206;
  - bumps per forward action: learn 0.708-0.759 vs frozen 0.732-0.763 (lower on 10/10, by about 3%).
  - So **most of the drop comes from moving forward less**, and only a small part from bumping less per forward move.
    This is why the secondary measure below exists.

## What is run (no new code in the brain, world or life)
- Brain, world, layouts and life: exactly `benchmarks/maze_signal.py` condition C0 at this commit (`life()` and
  `summary()` reused unchanged). 20 000 steps per window, window "on" then "off".
- Arms: `exd_intero` and `exd_frozen`.
- Seeds: **0-9, both arms, exactly once.**
  - Before this, seeds 0-9 were used only by the reference arms (random, smell, oracle; RESULTS_RUNG1_WORLD,
    2026-11-24), never by an ABI arm.
- The new runner `benchmarks/bump_confirm.py` refuses to run if any earlier `results/bump_confirm/` run exists.
- At most 2 worker processes. The peer session is told before the run.
- Cost: about 10 x 740 s + 10 x 175 s over 2 workers, about 1.3 h.

## Primary measure and criterion (window on)
- For each seed s: `d_s = bumps_1k(exd_intero, s) - bumps_1k(exd_frozen, s)`.
  - `bumps_1k` = all wall bumps in the 20 000-step "on" window x 1000 / 20 000, i.e. `summary()["on"]["bumps_1k"]`.
- Seeds are paired (same seed means the same world, layout and random streams for both arms), so only the 10 paired
  differences `d_s` are analysed.
- **Primary criterion (the main one, fixed):** `d_s < 0` on **>= 8/10** seeds.
- **95% interval:** a two-sided 95% confidence interval for the mean of the 10 paired differences.
  - Method: Student t, `mean(d) ± t(0.975, df=9) * sd(d) / sqrt(10)`.
  - `t(0.975, 9) = 2.2622`; `sd` is the sample standard deviation (n - 1).
  - Required: the upper end of the interval is < 0.
- Also reported, descriptive only: the exact two-sided sign-test p for the count of `d_s < 0`.

## Secondary measure (reported, and it decides how the result is worded)
- `bumps_per_forward` = bumps / forward actions in the "on" window (`summary()["on"]["bumps_per_forward"]`).
  - Paired difference, the same >= 8/10 count and the same t-interval.
- Forward-action share for both arms, descriptive.
- Window "off" (the later part of the same life): the primary numbers are reported, descriptive only.

## Readings (fixed now)
| primary 8/10 | 95% CI upper < 0 | secondary passes both | wording |
|---|---|---|---|
| yes | yes | yes | Confirmed: the system lowers bumps, partly by bumping less per forward move |
| yes | yes | no | Confirmed: the system lowers bumps, mainly by moving forward less, not by better-aimed forward moves |
| yes | no | - | The direction repeats, but the size is not established. Not confirmed |
| no | - | - | Not confirmed on independent seeds. The tuning-seed result does not generalise as stated |

## Rules
- Seeds 0-9 stay the independent evaluation set. No code, parameter or criterion changes because of the result.
- A crash is the only allowed reason for a rerun. It is written down with its traceback, and the rerun uses the same code.
- Any mistake found later is written as a dated note; the verdict above stands as computed.
- Effect on H2: H2's step-3 text says that seeds 0-9 are first used by an ABI arm there. That stays true for the
  *prior* arms. Nothing in H2 is tuned from this run, and H2's criteria do not use these C0 numbers. A dated note
  is added to `PROTOCOL_INNATE_PRIOR.md`.
