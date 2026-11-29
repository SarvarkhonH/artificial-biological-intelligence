# Results — the B+A brain on delayed reward (bridge F2a)

Protocol: `research/PROTOCOL_FIX_F2A_BA.md` (commit `670622e`), amendment A1 (`9c3a021`, approved by the owner
before any evaluation run). Code and tests: `abi/fix_f2a_ba.py`, `tests/test_fix_f2a_ba.py` (commit `6ec8064`,
7 tests passing; `BA/n0_j0` reproduces the F3 bench life `BA/F3_n0` exactly; with no mechanisms the life is
`bridge.life`). Brain: `abi/fix_pairs.py` at `cd0a1a6`, imported, not edited. Nothing changed after `6ec8064`.

## Run registry
| date | command | commit | output | used for |
|---|---|---|---|---|
| 2026-11-26 | `python -m abi.fix_f2a_ba --seeds 100 101 --conds BA/base BA/F2a_j2 --workers 1 --tag check` | 008b192 | `results/abi_fix_f2a_ba/20261126-175726-check` | original code check; led to A1 |
| 2026-11-26 | `python -m abi.fix_f2a_ba --seeds 100 101 --conds BA/n0_j2 --workers 1 --tag check-a1` | 6ec8064 | `results/abi_fix_f2a_ba/20261126-190907-check-a1` | code check (A1), not deciding |
| 2026-11-26 | `python -m abi.fix_f2a_ba --seeds 0 ... 9 --eval` | 6ec8064 | `results/abi_fix_f2a_ba/20261126-191743` | **the measurement (one run)** |

Code checks (seeds 100-101, not deciding): original `BA/base` 0.50 / 0.63 and `BA/F2a_j2` 0.44 / 0.49 (the A
sum cap, see A1); after A1 `BA/n0_j2` 0.68 / 0.90.

## Result, seeds 0-9, arm `external` (`correct` = last 100 choices of `learn`)
| condition | >= 0.80 | median [min-max] | trials to criterion, median (seeds) | reversal >= 0.80 | rewards in `learn` | bridge F2a, same delay: >= 0.80, median, reversal |
|---|---|---|---|---|---|---|
| BA/n0_j0 | **10/10** | 0.99 [0.97-1.00] | 50 (10) | 10/10 | 976 | 10/10, 0.98, 10/10 |
| BA/n0_j1 (350 ms) | **8/10** | 0.93 [0.72-1.00] | 225 (10) | 9/10 | 821 | 8/10, 0.90, 9/10 |
| BA/n0_j2 (700 ms) | 4/10 | 0.70 [0.28-0.90] | 150 (7) | 6/10 | 644 | 4/10, 0.69, 2/10 |
| BA/n0_j5 (1 750 ms) | 2/10 | 0.62 [0.39-0.94] | 550 (5) | 1/10 | 550 | 1/10, 0.51, 1/10 |

Per-seed values and weights: `results/abi_fix_f2a_ba/20261126-191743/results.json`. Bridge column:
`research/RESULTS_BRIDGE.md`.

## Verdict (pre-registered rule)
**B+A does NOT fix the F2a break.** `BA/n0_j0` (10/10) and `BA/n0_j1` (8/10) are LEARNED; `BA/n0_j2` is not (4/10).

Registered reading for this case: not fixed, and `BA/n0_j2` is not worse than the bridge (4/10 = 4/10). B+A
does not help with delay and does no harm on the deciding measure. Delay stays an open break. The maze
carry-over may go ahead with delay named as a known gap.

## What else the data shows (reported, not deciding)
- The gate B did not cut delayed credit in the way the protocol feared. At j = 1 and 2 the seed counts equal
  the bridge's, and the medians are equal or slightly higher.
- Reversal is better at j = 2 (6/10 against 2/10). At the other delays it is equal.
- At j = 5, 2/10 seeds pass against 1/10, and the median is 0.62 against 0.51. On 10 seeds this is not a
  difference to build on.
- No delay: B+A learns faster than the bridge (median 50 trials against 100) and its weights are cleaner (cue
  onto the correct pool at 2.9-4.0, onto the other at 0.00-0.01).
- With delay, wrong-pool weights stay at 0.2-2.0 on the failing j = 2 seeds. The credit is still spread onto
  the wrong pool. B+A does not separate the deciding choice from the choices in between.
- The reference is not perfectly matched. Bridge F2a has no extra channels; a brain with 128 silent channels,
  no B+A and delay was not run (A1, point 5). On the bridge, `F3 n = 0` gave the same numbers as `base`, so the
  silent channels alone are not expected to matter. That was not measured under delay.

## Next (not started; needs its own protocol and the owner's decision)
Neither a longer trace (T) nor B+A fixes delay at j = 2. The open candidate is still the one in
`research/RESULTS_FIX_F2A.md`: a tag kept apart from later choices, for example one consolidated only by the
next dopamine event. For the maze, delay is a known gap next to the A sum cap, which the maze bench is
working on separately (deviation D4 in `research/PROTOCOL_RUNG1_WORLD.md`).
