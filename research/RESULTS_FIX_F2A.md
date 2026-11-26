# Results — fix bench F2a, mechanism T (tau_c = 1000 ms)

Protocol: `research/PROTOCOL_FIX_F2A.md` (commit `6a43a52`). Code and tests: `abi/fix_f2a.py`,
`tests/test_fix_f2a.py` (commit `2bc3e28`, 6 tests passing; with tau_c = 200 ms the life reproduces
`bridge.life` exactly). Nothing was changed after the code commit.

## Run registry
| date | command | commit | output | used for |
|---|---|---|---|---|
| 2026-11-26 | `python -m abi.fix_f2a --seeds 100 101 --conds T/base T/F2a_j2 --arms external --workers 1 --tag check` | 2bc3e28 | `results/abi_fix_f2a/20261126-162624-check` | code check, not deciding |
| 2026-11-26 | `python -m abi.fix_f2a --seeds 0 ... 9 --eval --workers 1` | 2bc3e28 | `results/abi_fix_f2a/20261126-162657` | **the measurement (one run)** |

Code check (seeds 100-101, not deciding): `T/base` 0.63 and 0.85, `T/F2a_j2` 0.89 and 0.78.

## Result, seeds 0-9 (`correct` = last 100 choices of `learn`)
| condition | arm | >= 0.80 | mean / median | bridge, same condition (tau_c 200 ms) | reversal >= 0.80 |
|---|---|---|---|---|---|
| T/base | external | **9/10** | 0.90 / 0.92 | 10/10, 0.98 | 6/10 |
| T/F2a_j1 (350 ms) | external | 7/10 | 0.86 / 0.92 | 8/10, 0.90 | 8/10 |
| T/F2a_j2 (700 ms) | external | 5/10 | 0.78 / 0.80 | 4/10, 0.69 | 1/10 |
| T/F2a_j5 (1 750 ms) | external | 0/10 | 0.60 / 0.58 | 1/10, 0.51 | 3/10 |
| T/F3_n8 (side report) | external | 0/10 | 0.53 / 0.51 | 1/10, 0.56 | 0/10 |
| T/base | on | 8/10 | 0.87 / 0.92 | 10/10 | 6/10 |
| T/F2a_j1 | on | 5/10 | 0.82 / 0.81 | 9/10 | 6/10 |
| T/F2a_j2 | on | 2/10 | 0.70 / 0.69 | 3/10 | 4/10 |
| T/F2a_j5 | on | 0/10 | 0.55 / 0.56 | 0/10 | 2/10 |

Per-seed values: `results/abi_fix_f2a/20261126-162657/results.json`. Bridge column: `research/RESULTS_BRIDGE.md`.

## Verdict (pre-registered rule)
**T does NOT fix the F2a break.** `T/base` is still LEARNED (9/10), but `T/F2a_j2` is not (5/10), and
`T/F2a_j1`, LEARNED in the bridge (8/10), drops to 7/10.

The registered reading for this case: a longer trace alone is not enough, and the likely obstacle is credit
diluted onto the choices made in between. That is an interpretation, not shown here.

## What changed, honestly
- At 700 ms the median rose from 0.69 to 0.80 and one more seed passed (4 -> 5/10). The trace therefore helps
  somewhat at the delay it was meant for.
- It costs elsewhere:
  - the base task is slower and less reliable (mean 0.98 -> 0.90; trials to criterion median 100 -> 200);
  - j = 1 is no longer LEARNED;
  - reversal is worse in almost every condition (`T/F2a_j2`: 1/10);
  - the `on` arm gets worse at every level.
- The side report gets worse too: `T/F3_n8` drops from 1/10 to 0/10. A longer trace is not a good partner for
  the F3 fix.
- Net: T is not carried forward.

## Next (not started; a new protocol is needed and it is the owner's decision)
The data points at the intervening choices, which also hold eligibility when the delayed dopamine arrives.
B+A fixed F3 n = 8 (`research/RESULTS_FIX_F3_PAIRS.md`, 10/10). Its mechanism B, the efference-copy gate,
erases eligibility on the pools that were NOT chosen, but it does not separate one trial's choice from the next.
The open candidate is a mechanism that keeps the tag of the deciding choice apart from later choices, for example
a tag consolidated only by the next dopamine event. This needs its own protocol and one pre-fixed constant.
