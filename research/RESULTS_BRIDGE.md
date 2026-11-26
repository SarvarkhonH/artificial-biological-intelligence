# Results — bridge bench (operant task -> maze, one difference at a time)

Protocol: `research/PROTOCOL_BRIDGE.md` (commit `20615b0`) with amendment A1 (commit `0e8154d`).
Code and tests: `abi/bridge.py`, `tests/test_bridge.py` (commit `d4c49c4`, 125 tests passing). No constant,
level or criterion was changed after the code commit.

## Run registry (every run of this bench)
| date | command | commit | output | used for |
|---|---|---|---|---|
| 2026-11-25 | first draft, seed 100, stopped unread (see A1) | uncommitted | - | nothing |
| 2026-11-25 | `python -m abi.bridge --seeds 100 --tag debug` (x2) | d4c49c4 | `results/abi_bridge/20261125-17*-debug` | technical smoke test only |
| 2026-11-25 | `python -m abi.bridge --seeds 100 ... 109 --tag tuning` | d4c49c4 | `results/abi_bridge/20261125-181138-tuning` | tuning seeds, not deciding |
| 2026-11-25/26 | `python -m abi.bridge --seeds 0 ... 9 --eval` | d4c49c4 | `results/abi_bridge/20261125-222058` | **the measurement (one run)** |

`results/` is not in git; the paths are on the owner's machine. During the evaluation the laptop slept for
some hours; processes were suspended and resumed. Results are seeded and unaffected; `wall_s` of the lives
running at that moment is inflated (largest: F3 n = 128, arm `on`, seed 0, 19 646 s).

## Validity (seeds 0-9)
- `off` below 0.80 in `learn` on 10/10 seeds at every one of the 15 levels (needed >= 9/10). Chance holds:
  about 0.50 with 2 pools, 0.21 with 5.
- Level 0 (`base`) LEARNED: 10/10, median 0.98, reversal 10/10. Same as the operant bench
  (`research/RESULTS_OPERANT.md`: external 10/10, on 10/10, off 0/10); `tests/test_bridge.py` shows level 0 is
  the operant brain choice for choice. `F3 n = 0` (128 silent channels built) gives identical numbers to `base`.
- The bench is valid; conclusions below may be drawn.

## Result, seeds 0-9 (arm `external` decides; `correct` = last 100 choices of `learn`)
| condition | >= 0.80 | median [min-max] | `on` | trials to criterion, median (seeds reaching it) | holds at end | reversal >= 0.80 | rewards in `learn` |
|---|---|---|---|---|---|---|---|
| base | **10/10** | 0.98 [0.92-1.00] | 10/10 | 100 (10) | 10/10 | 10/10 | 964 |
| F1 p = 0.5 | 7/10 | 0.86 [0.72-0.94] | 8/10 | 150 (10) | 6/10 | 9/10 | 407 |
| F1 p = 0.2 | 4/10 | 0.77 [0.66-0.92] | 6/10 | 400 (10) | 4/10 | 8/10 | 143 |
| F1 p = 0.05 | 1/10 | 0.70 [0.59-0.81] | 1/10 | 600 (5) | 2/10 | 0/10 | 29 |
| F2a j = 1 (350 ms) | **8/10** | 0.90 [0.67-0.99] | 9/10 | 200 (10) | 8/10 | 9/10 | 793 |
| F2a j = 2 (700 ms) | 4/10 | 0.69 [0.40-0.97] | 3/10 | 200 (8) | 4/10 | 2/10 | 671 |
| F2a j = 5 (1 750 ms) | 1/10 | 0.51 [0.20-0.82] | 0/10 | 275 (4) | 2/10 | 1/10 | 499 |
| F2b k = 2 | 7/10 | 0.86 [0.72-0.96] | 8/10 | 150 (10) | 7/10 | 9/10 | 373 |
| F2b k = 3 | 7/10 | 0.84 [0.71-0.96] | 7/10 | 300 (10) | 9/10 | 3/10 | 201 |
| F2b k = 5 | 4/10 | 0.74 [0.58-0.89] | 3/10 | 550 (7) | 5/10 | 1/10 | 50 |
| F3 n = 0 | **10/10** | 0.98 [0.92-1.00] | 10/10 | 100 (10) | 10/10 | 10/10 | 965 |
| F3 n = 8 | 1/10 | 0.56 [0.46-0.83] | 0/10 | 750 (4) | 2/10 | 2/10 | 566 |
| F3 n = 32 | 0/10 | 0.51 [0.44-0.54] | 0/10 | - (0) | 0/10 | 0/10 | - |
| F3 n = 128 | 0/10 | 0.51 [0.48-0.63] | 0/10 | - (0) | 0/10 | 0/10 | - |
| F4 m = 5 | **10/10** | 0.94 [0.86-0.97] | 10/10 | 200 (10) | 10/10 | 10/10 | 812 |

Per-seed values: `results/abi_bridge/20261125-222058/results.json`.

## Break points (pre-registered rule: first level not LEARNED)
| factor | break point | the maze | reading (rule written before the run) |
|---|---|---|---|
| F1 reward frequency | p = 0.5 (7/10, median 0.86 - just under the bar) | far rarer than p = 0.05 | breaks milder than the maze: sufficient cause |
| F2a delayed reward | j = 2 trials = 700 ms (4/10) | rewards many steps after the deciding action | sufficient cause |
| F2b chain | k = 2 (7/10, median 0.86 - just under the bar) | food needs a sequence | sufficient cause, but see confound |
| F3 crowded input | n = 8 (1/10; about 4 noise channels on per trial) | about 70 of 297 channels on | sufficient cause; the sharpest break |
| F4 actions | none - LEARNED at m = 5 | 5 actions | not by itself the cause |

So four of the five factors break alone at levels milder than the maze. The maze has all of them at once.

How strong each break is matters for what to test next, and it is not the same for all:
- **Large breaks:** F3 (n = 8 median 0.56; n = 32 at chance) and F2a (j = 2 median 0.69; j = 5 at chance).
- **Marginal breaks:** F1 p = 0.5 and F2b k = 2 fail by one seed (7/10), with medians 0.86. On tuning seeds
  the same two levels gave 5/10 and 7/10, and F1 was not monotonic there (p = 0.2 gave 7/10). These breaks are
  real by the rule, but small.

## Required notes
- **j = 0 timing.** At level 0, dopamine is released in the first millisecond after the 50 ms choice window
  closes; the spikes that decided the choice are 0-50 ms old (trace 200 ms). With delay j it arrives
  j x 350 ms later (350, 700, 1 750 ms; verified to the millisecond in `test_f2a_delay_in_brain_milliseconds`),
  after j further choices, each with its own fresh trace.
- **F2a, accuracy and speed versus delay** (seeds 0-9, `external`): median `correct` 0.98 / 0.90 / 0.69 / 0.51
  at 0 / 350 / 700 / 1 750 ms. Trials to criterion: 100 / 200 / 200 / 275, but the seeds that reach it fall
  10 / 10 / 8 / 4, so the speed at 700 and 1 750 ms is that of the few seeds that learn. In brain time: about
  35 s / 70 s / 70 s / 96 s of simulated time. Tuning seeds broke later (j = 5; j = 2 gave 9/10). The
  `on` arm breaks at j = 2 on both seed sets (3/10 and 2/10).
- **F2b confound.** A longer chain also means fewer rewards (373 / 201 / 50 at k = 2 / 3 / 5, against 407 /
  143 / 29 at p = 0.5 / 0.2 / 0.05). Chains with about as many rewards as a p-level do about as well
  (k = 2 vs p = 0.5: 7/10 and 7/10), which fits "the chain hurts mainly by making reward rare". This bench
  cannot separate the two.
- **F3 compute time.** 128 extra channels are built at every F3 level: 5 330 neurons against 130. Median life
  about 258 s (min 201 s) against about 10 s for `base`, about 25x; it barely depends on how many channels are
  noisy. F3 was 120 of the 450 lives and about 85 % of the run time.

## Post-hoc observation (not pre-registered; from weights recorded in every life)
Mean cue-to-pool weights at the end of `learn`, arm `external`, seeds 0-9 (w_max = 4, w_init = 0.1):
| condition | rewarded pair | unrewarded pair | a cue with both pools > 2 | a cue with both pools < 0.5 |
|---|---|---|---|---|
| base | 3.04 | 0.13 | 0/10 | 0/10 |
| F1 p = 0.5 | 2.09 | 0.46 | 1/10 | 4/10 |
| F2a j = 2 | 1.85 | 0.92 | 2/10 | 4/10 |
| F2a j = 5 | 0.89 | 0.89 | 0/10 | 3/10 |
| F3 n = 8 | 2.26 | 1.63 | 9/10 | 6/10 |
| F3 n = 128 | 1.56 | 1.45 | 6/10 | 7/10 |

With noise channels the weights of a cue grow toward BOTH pools (9/10 seeds at n = 8), the unspecific growth
seen in the maze. With long delay the weights simply stay unselective. This describes the failure; it is not a
tested explanation.

## What this does and does not say
- It says where learning stops, as pre-registered: four separate differences between the two tasks each
  stop it at levels milder than the maze. The maze failure needs no single cause to explain it.
- It does not say how to fix it, and no fix is part of this protocol. Limits as registered: cues are separate
  populations, no space, no body in the main arm.
- Choosing the next hypothesis is the owner's decision. The two large breaks, F3 (credit leaking onto
  co-active inputs) and F2a (credit beyond the 200 ms trace), are the strongest candidates in the data.
