# Results — fix bench for the crowded-input break (bridge F3)
Protocol: `research/PROTOCOL_FIX_F3.md` (c0a8048). Code: `abi/fix_f3.py` + `tests/test_fix_f3.py` (51953dd, 7 tests pass).

## Run registry
| run | seeds | commit | log | deciding |
|---|---|---|---|---|
| `results/abi_fix_f3/20261126-093451-check` | 100, 101 (n = 8 only) | 51953dd | `check_100-101.log` | no (code check) |
| `results/abi_fix_f3/20261126-095236` | 0-9, all 7 conditions | 51953dd | `eval_0-9.log` | **yes — the one measurement** |

    python -m abi.fix_f3 --seeds 0 1 2 3 4 5 6 7 8 9 --eval

## Verdict (criteria fixed in the protocol: `correct` >= 0.80 on >= 8/10 seeds, arm `external`)
| condition | learn mean | seeds >= 0.80 | reversal mean | reversal >= 0.80 |
|---|---|---|---|---|
| bridge, no mechanism, F3_n8 (`results/abi_bridge/eval_0-9.log`) | 0.60 | 1/10 | — | — |
| **B** F3_n8 | 0.75 | 5/10 | 0.76 | 6/10 |
| **A** F3_n8 | 0.77 | 4/10 | 0.77 | 3/10 |
| **C** F3_n8 | 0.59 | 0/10 | 0.58 | 1/10 |
| C F3_n8 `off` (chance check) | 0.51 | 0/10 | 0.48 | 0/10 |
| B F3_n0 | 0.99 | 10/10 | 1.00 | 10/10 |
| A F3_n0 | 0.97 | 10/10 | 0.96 | 10/10 |
| C F3_n0 | 0.97 | 10/10 | 0.96 | 10/10 |

**No mechanism FIXES n = 8.** None of B, A, C breaks the base task (n0 10/10 each); C's chance check is clean
(`off` 0/10). B and A raise the n = 8 mean (0.60 -> 0.75 / 0.77) and the pass count (1 -> 5 / 4), but both stay
below 8/10. C does nothing (0.59 vs 0.60). Per the protocol, n = 32 / 128 are NOT run, nothing goes to the maze,
and the next step is a new protocol for pairs (B+A, B+C).

The check seeds were misleading: A passed 2/2 on 100-101 and B 0/2; on 0-9 they are 4/10 and 5/10. Two seeds
say nothing - which is why they were not deciding.

## What the end weights show (read from the log, not tested)
Weights printed as cue -> [pool 0, pool 1]; correct in `learn` is A -> 0, B -> 1.
- **B fails differently from the bridge brain.** Every B life ends selective (the losing pool of a learned cue is
  near 0). The 5 failures split in two: seeds 0, 4, 8 - cue B is ~0 onto BOTH pools (e.g. seed 0: B [0.00, 0.22]),
  so cue B is decided by noise channels; seeds 1, 5 - both cues learned and selective, but `correct` is 0.62/0.79,
  so noise channels still win some choices. Reading: the gate removes the "both pools grow" failure the protocol
  hypothesised, and exposes a second one - once the wrong pool is chosen for a cue, only that pool gets
  eligibility, the negative dopamine pushes it down, and the right pool is never tried often enough (an
  exploration collapse). B's reversal is often high even when learn failed (seed 0: 0.51 -> 0.93), consistent
  with "the cue that was never learned is free to learn later".
- **A still grows onto both pools** in its failures (seed 1: A [3.28, 2.14]; seed 6: A [3.71, 2.29]). Known
  limit of the registered rule: with fast growth the common shift pushes small weights below 0, the clip holds
  them at 0, and the sum is not restored (seen while testing: the sum up to ~400 above birth, ~190k weights
  clipped at 0). A slows the growth but does not force selection.
- **C** leaves the "one cue strong onto both pools" pattern unchanged (seed 3: A [4.00, 3.54]).

## What this means for the maze
Crowded input is still unsolved at n = 8; the maze has ~70 lit channels. B and A each solve about half the
problem, and they fail in different ways (B: exploration; A: unselective growth), which is the reason to test the
pair B+A next. Nothing here is evidence for the maze yet.
