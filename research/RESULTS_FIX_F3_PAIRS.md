# Results — fix bench F3, pair B+A
Protocol: `research/PROTOCOL_FIX_F3_PAIRS.md` (0822aa2). Code: `abi/fix_pairs.py` + `tests/test_fix_pairs.py`
(245b01b; 12 tests pass together with tests/test_fix_f3.py).

## Run registry
| run | seeds | commit | log | deciding |
|---|---|---|---|---|
| `results/abi_fix_pairs/20261126-161025` | 100, 101 (n = 8 only) | 245b01b | `check_100-101.log` | no (code check) |
| `results/abi_fix_pairs/20261126-161437` | 0-9, BA/F3_n8 + BA/F3_n0 | 245b01b | `eval_0-9.log` | **yes — the one measurement** |

    python -m abi.fix_pairs --seeds 0 1 2 3 4 5 6 7 8 9 --eval

## Verdict (`correct` >= 0.80 on >= 8/10 seeds, arm `external`)
| condition | learn mean | seeds >= 0.80 | min seed | reversal mean | reversal >= 0.80 |
|---|---|---|---|---|---|
| bridge, no mechanism, F3_n8 | 0.60 | 1/10 | — | — | — |
| B alone, F3_n8 (`RESULTS_FIX_F3.md`) | 0.75 | 5/10 | 0.51 | 0.76 | 6/10 |
| A alone, F3_n8 | 0.77 | 4/10 | 0.63 | 0.77 | 3/10 |
| **B+A, F3_n8** | **0.98** | **10/10** | 0.94 | 0.98 | 10/10 |
| **B+A, F3_n0** | **0.99** | **10/10** | 0.97 | 0.99 | 10/10 |

**B+A FIXES n = 8** (n8 LEARNED and n0 still LEARNED). Every one of the 20 lives ends with each cue strong onto its
correct pool and ~0 onto the other (e.g. seed 0: A [3.99, 0.00], B [0.00, 3.93]); neither failure mode of the
single mechanisms (B: a collapsed cue near 0 on both pools; A: growth on both pools) appears. Reversal, which
does not decide, is also 10/10.

Reading (not shown by this run): consistent with the pre-registered hypothesis that the two single-mechanism
failures are complementary - B gives selection, A lifts a collapsed cue back into play. An ablation that would
show it directly (which synapses A raises in a B-collapse life) has not been run.

## Next, as registered
n = 32 and n = 128, same seeds, same rule, one run each (below). Fixing n = 128 sends B+A to the maze as a
pre-registered deviation of `PROTOCOL_RUNG1_WORLD.md`. Still untested here: rare reward (F1), delayed reward
(F2a, being worked on separately), and the maze itself.
