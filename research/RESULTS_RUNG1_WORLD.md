# Results — Rung 1 in the world

Protocol: `research/PROTOCOL_RUNG1_WORLD.md` (committed first, `f7d2b97`). Frozen baseline: tag `baseline-2026-11-24`.
Every run on evaluation seeds 0–9 is listed here. Numbers are mean ± 95% CI over the 10 seeds, as written by
`benchmarks/run.py` into `results/benchmarks/<agent>/<run>/summary.json`.

## Run registry
| date | arm | command | git commit | run directory |
|---|---|---|---|---|
| 2026-11-24 | A5 random | `python -m benchmarks.run --agent random --tests 1 --seeds 10 --workers 2` | f7d2b97 | `results/benchmarks/random/20261124-225713` |
| 2026-11-24 | A4 smell | `python -m benchmarks.run --agent smell --tests 1 --seeds 10 --workers 2` | f7d2b97 | `results/benchmarks/smell/20261124-225739` |
| 2026-11-24 | A6 oracle | `python -m benchmarks.run --agent oracle --tests 1 --seeds 10 --workers 2` | f7d2b97 | `results/benchmarks/oracle/20261124-225804` |

No ABI arm (A1–A3) has been run yet: the ABI agent does not exist.

## Reference arms — benchmark #1 survival, full mode (20 000 steps per window)
| arm | faints / 1k, smell on (primary) | food / 1k, smell on | faints / 1k, smell off | food / 1k, smell off | repository pass (<= 0.10 x random) |
|---|---|---|---|---|---|
| A5 random | 3.32 ± 0.13 | 0.59 ± 0.11 | 3.49 ± 0.27 | 0.57 ± 0.23 | 0/10 |
| A4 smell reflex | 2.38 ± 0.56 | 1.43 ± 0.44 | 3.24 ± 0.59 | 0.85 ± 0.47 | 0/10 |
| A6 oracle | 0.01 ± 0.01 | 8.34 ± 1.27 | 0.01 ± 0.02 | 6.63 ± 1.62 | 10/10 |

Per seed, faints / 1k with smell on (seeds 0–9):
- random: 3.30, 3.20, 2.95, 3.55, 3.55, 3.30, 3.15, 3.45, 3.35, 3.40
- smell:  2.90, 2.85, 3.10, 2.70, 1.15, 1.85, 3.10, 1.10, 2.95, 2.15
- oracle: 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.05, 0.00, 0.00

## What these numbers set up
- The task is solvable (oracle: almost no faints) and not trivial (random: 3.3 faints per 1 000 steps).
- The hand-coded reflex is only about 28% better than random with smell and about 7% without, and it varies a lot
  between layouts (1.10 to 3.10). So criterion S2 ("beat the reflex on >= 8/10 seeds") asks for a real but
  modest gain; the repository pass rule (>= 90% fewer faints than random) is far beyond it.
- Target for arm A3 (frozen ABI): it must sit near 3.3, like random. Clearly lower means the wiring hides a reflex.

## Runner check (2026-11-25)
`python -m benchmarks.rung1 --arms random smell --seeds 0 1 2 3 4 5 6 7 8 9` (the quarter runner) against the raw files of
the three runs above: 0 mismatches in 160 counts (faints, food, random faints, random food; 2 arms x 10 seeds x
2 windows). `tests/test_rung1.py` repeats this check in quick mode. Correction: the per-seed smell line above
was first written in job-completion order (`summary.json` keeps that order); it now follows seeds 0-9 as read
from `raw/test1_seed<S>.json`. Means and intervals were not affected.

## ABI arms on evaluation seeds 0-9
(not run yet - no configuration has been frozen)

## Tuning log (seeds 100 and 101 only; NOT evaluation, not evidence for or against the hypothesis)
Agent: `abi/agent.py` (748 neurons, 64 800 plastic synapses, 20 ms of brain time per world step; a 40 000-step
life takes 40-75 s). Command: `python -m benchmarks.rung1 --arms <arm> --seeds 100 101 --set <overrides>`.
Random agent on the same layouts: 2.95 (seed 100), 3.10 (seed 101) faints / 1k, smell on.

| date | arm | overrides | faints / 1k on (100, 101) | food / 1k on | end state |
|---|---|---|---|---|---|
| 2026-11-25 | abi_frozen | (defaults) | 3.35, 3.35 | 0.70, 0.50 | actions uniform (7 945-8 055 each of 40 000) |
| 2026-11-25 | abi_intero | (defaults) | 2.95, 3.15 | 0.80, 0.70 | 83-91% of weights at w_max, actions uniform |
| 2026-11-25 | abi_intero | da_tonic=0 | 3.30, 3.05 | 0.70, 0.70 | 91-92% at w_max, actions uniform |
| 2026-11-25 | abi_intero | da_tonic=0 tau_c=200 | 3.40, 2.70 | 0.50, 1.00 | 77-78% at w_max, actions uniform |
| 2026-11-25 | abi_intero | da_tonic=0 da_food=5 da_pain=2.5 | 3.45, 3.25 | 0.40, 0.65 | 91-92% at w_max, actions uniform |
| 2026-11-25 | abi_intero | a_minus=0 da_tonic=0 motor_bias=2 tau_c=200 w_max=20 | 3.20, 3.10 | 0.60, 0.70 | weights ~0, actions uniform |
| 2026-11-25 | abi_intero | same, tau_c=1000 | 3.60, 3.45 | 0.30, 0.60 | weights ~0, actions uniform |
| 2026-11-25 | abi_intero | same as row 6, da_food=5 | 3.45, 3.10 | 0.40, 0.65 | mean weight 3.9-5.9, EAT chosen least, no gain |

What was measured: the frozen newborn acts like the random agent (the reflex check holds on these two seeds).
No learning configuration tried so far differs from random; in every one the action counts stay uniform.

Why, as far as these runs show (the first is measured, the others are reasoning to be tested):
1. With the standard LTD-dominant STDP window, weights saturate within 2 000 steps without a single meal
   (72% at w_max): frequent pain dips (bumps, ~14% of steps) multiply a negative eligibility and potentiate.
2. With LTP-only eligibility the same frequent dips pin every weight at 0; raising the food burst makes all
   active inputs grow together, so no input becomes specific to an action.
3. All five motor pools get the same input and all of them spike in every step (17-18 motor spikes per step),
   so the eligibility does not single out the action that was taken.
4. A random newborn eats about 12 times in 20 000 steps: very few reward events to learn from.
