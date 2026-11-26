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

## Tuning log after deviation D1 (lateral inhibition), 2026-11-25 - seeds 100 and 101 only, NOT evaluation
Protocol deviation D1 was committed first (`1fc9f15`). The seven rows above are unchanged.

Step 1 - does the inhibition select an action? Frozen newborn, seed 100, 1 500 steps
(scratch probe; "winner share" = spikes of the chosen pool / all motor spikes; 0.20 would be no selection):

| noise | inhibition off | w_inh = 3 | w_inh = 8 |
|---|---|---|---|
| per-neuron only (bias 3.5, s.d. 3) | 0.30 | - | 0.31 |
| per-neuron only, stronger inhibition (w_inh 20-40, w_mi 30-60) | - | 0.29-0.30 | - |
| pool-level noise s.d. 3 (bias 2.5, per-neuron s.d. 1) | 0.60 | 0.68 | 0.68 |
| pool-level noise s.d. 5 (bias 1.5, per-neuron s.d. 0.5) | 0.66 | 0.72 | 0.73 |

- With independent noise per neuron the inhibition does nothing: interneurons fire (16-110 spikes per step) but
  motor spiking does not fall and with strong inhibition it rises (22 -> 53 spikes per step). This looks like
  the post-inhibitory rebound already logged in `abi/pavlov.py`; not tested further.
- A noise current shared by each pool (new Config field `motor_sigma_pool`, same for all pools; part of declared
  item 4, the noise) is what creates a winner: 0.30 -> 0.60-0.66. Inhibition adds 0.06-0.08 on top.
- Action counts stay uniform in every row (265-330 of 1 500 each).

Step 2 - does it learn? `python -m benchmarks.rung1 --arms abi_intero abi_intero_noinh --seeds 100 101 --set
motor_bias=1.5 motor_sigma=0.5 motor_sigma_pool=5 w_inh=3 a_minus=0 da_tonic=0 tau_c=200 w_max=20 [da_food=5]`.
Random agent on the same layouts: 2.95 (seed 100), 3.10 (seed 101).

| arm | da_food | faints / 1k on (100, 101) | food / 1k on | end state |
|---|---|---|---|---|
| abi_intero (inhibition on) | 1 | 3.50, 3.65 | 0.50, 0.35 | weights ~0, winner share 0.74, actions uniform |
| abi_intero_noinh (off) | 1 | 3.70, 3.45 | 0.30, 0.50 | weights ~0, winner share 0.67, actions uniform |
| abi_intero (inhibition on) | 5 | 3.65, 3.30 | 0.40, 0.45 | mean weight 3.0-7.9, 94-119 motor spikes per step, winner share 0.33 |
| abi_intero_noinh (off) | 5 | 3.35, 3.30 | 0.65, 0.45 | mean weight 5.8-7.9, 130-139 motor spikes per step, winner share 0.30 |

Result: lateral inhibition did not produce learning. With or without it, no configuration differs from the
random agent on these two seeds (all eleven learning configurations so far: 2.70-3.70 faints / 1k against
2.95-3.10 for random). Selecting one action per step was necessary to test, but it is not the missing piece.
What remains from the first list: either pain dips keep every weight at zero, or food bursts make all active
inputs grow together and the selection is lost again (winner share back to 0.30-0.33).

Not yet done: no configuration is frozen, so nothing has been run on seeds 0-9; only 2 of the 10 tuning seeds
were used; abi_external has not been run at all.


## Tuning log after deviation D2 (reward baseline, pre-before-post eligibility), 2026-11-25
Seeds 100-109 only, NOT evaluation. Deviation D2 was committed first (`22f350e`). Earlier rows are unchanged.
2 x 2 ablation of `abi_intero`, every other constant at the committed defaults, `baseline_tau` = 500 steps set
in advance. Commands: `python -m benchmarks.rung1 --arms <arm> --seeds 100 ... 109 [--set baseline_tau=500] [--set a_minus=0]`
(run directories `results/rung1_world/20261125-12*-d2-*`). Random agent on the same ten layouts: 3.17.

| variant | faints / 1k on (mean of 10) | food / 1k on | vs frozen, paired by seed | weights at w_max | mean weight | motor spikes / step | winner share |
|---|---|---|---|---|---|---|---|
| abi_frozen | 3.21 | 0.67 | - | 0% | 0.05 | 24 | 0.30 |
| neither change | 3.16 | 0.66 | better on 5/10, diff -0.05 +- 0.30 | 89% | 5.48 | 220 | 0.21 |
| baseline only | 3.21 | 0.67 | better on 5/10, diff -0.00 +- 0.25 | 1% | 1.05 | 71 | 0.24 |
| a_minus = 0 only | 3.28 | 0.64 | better on 4/10, diff +0.07 +- 0.29 | 0% | 0.01 | 24 | 0.29 |
| both | 3.18 | 0.68 | better on 6/10, diff -0.03 +- 0.28 | 33% | 3.48 | 140 | 0.22 |

(diff = variant minus frozen, 95% t-interval, n = 10; negative would be better.)

Result: neither change, alone or together, moves the agent away from the frozen arm or from random. Every
interval contains 0, no variant improves within the life (last quarter below first on 2-4 of 10 seeds, frozen
1 of 10), and the action shares are 0.199-0.202 in every variant (largest share of any action in any seed: 0.205).

Against what was written in advance in D2:
- "Weights no longer all at w_max or 0": holds for the baseline (89% -> 1% at w_max), and for both together
  the weights spread (33% at w_max). With `a_minus = 0` alone they are still pinned at 0.
- "Action counts stop being uniform": did NOT happen in any variant.

What this run does not separate: these four variants keep the original motor noise (independent per neuron, no
lateral inhibition), where the chosen pool has only 0.21-0.30 of the motor spikes. The operant bench that
learned used pool-level noise and inhibition (winner share about 0.7). So "baseline + a_minus = 0 with a clear
winner" has not been tried in the maze yet. Reward scarcity (about 13 meals per 20 000 steps), the sensory
coding and credit over several steps are also untested as causes.

## Tuning log: operant action-selection settings with both D2 changes, 2026-11-25
Seeds 100-109 only, NOT evaluation. All three variants: `--set motor_bias=1.5 motor_sigma=0.5 motor_sigma_pool=5
w_inh=3`; the two learning variants add `baseline_tau=500 a_minus=0`. Everything else at the committed defaults
(so `tau_c` = 1 s and tonic dopamine = 0.002, unlike the operant bench: 200 ms and 0).
Run directories `results/rung1_world/20261125-16*-d3-*`. Random agent on the same layouts: 3.17.

| variant | faints / 1k on | food / 1k on | vs frozen, paired by seed | weights at w_max | mean weight | motor spikes / step | winner share |
|---|---|---|---|---|---|---|---|
| abi_frozen | 3.17 | 0.68 | - | 0% | 0.05 | 22 | 0.73 |
| abi_intero, both changes, inhibition | 3.19 | 0.67 | better on 5/10, diff +0.02 +- 0.17 | 43% | 3.91 | 116 | 0.33 |
| abi_intero_noinh, both changes | 3.17 | 0.71 | better on 5/10, diff +0.00 +- 0.21 | 28% | 3.55 | 130 | 0.31 |

Result: no difference from the frozen arm or from random; action shares 0.199-0.201 in every variant.
What is measured: the newborn has a clear winner (0.73), and after a life of learning it is gone (0.33) -
weights grew on all inputs to all pools (mean 0.05 -> 3.9) and the sensory drive (116 motor spikes per step
against 22) swamps the noise that picks the action. So learning here is unspecific growth, not selection.
Not yet tested: whether that growth comes from the tonic dopamine (0.002 x an eligibility that is now never
negative) and the 1 s eligibility trace, the two constants that still differ from the operant bench.

## Final configuration check: the full operant configuration in the maze, 2026-11-25
Seeds 100-109 only, NOT evaluation. Agreed with the owner beforehand as the last configuration test.
Previous run plus the two constants that still differed from the operant bench: `--set motor_bias=1.5
motor_sigma=0.5 motor_sigma_pool=5 w_inh=3 baseline_tau=500 a_minus=0 da_tonic=0 tau_c=200`
(`results/rung1_world/20261125-172421-d4-full`). Frozen arm: the run above (these two constants do not act on it).

| variant | faints / 1k on | food / 1k on | vs frozen, paired by seed | weights at w_max | mean weight | motor spikes / step | winner share | action shares F, L, R, EAT, STAY |
|---|---|---|---|---|---|---|---|---|
| random agent | 3.17 | - | - | - | - | - | - | 0.20 each |
| abi_frozen | 3.17 | 0.68 | - | 0% | 0.05 | 22 | 0.73 | 0.201 0.200 0.199 0.200 0.200 |
| abi_intero, full operant configuration | 3.40 | 0.52 | better on 3/10, diff +0.23 +- 0.27 | 28% | 3.62 | 115 | 0.34 | 0.189 0.203 0.202 0.203 0.204 |

Result: no learning. The agent is, if anything, slightly worse than its frozen copy (interval contains 0) and
eats less (0.52 against 0.68 meals per 1 000 steps). The only visible change in behaviour is a small drop of
FORWARD (0.189), the action that pain from bumping follows.
The guess written above is refuted: with tonic dopamine at 0 and a 200 ms trace the unspecific growth is still
there (mean weight 3.62, winner share 0.73 -> 0.34). So it does not come from tonic dopamine.

Conclusion of the configuration tests (about 25 configurations, tuning seeds only): the rule and settings that
learn the operant task on 10/10 seeds do not learn the maze. Constants are not changed further. What differs
between the two tasks and is still untested: reward frequency (about 13 meals per 20 000 steps against one
reward per correct trial), credit over several steps (food comes after a chain of actions, not after one),
and the input (297 always-active channels against 2 separate cues).

## Deviation D3 (B+A in the maze), step 1: tuning seeds 100-109, 2026-11-26 - NOT evaluation
Deviation D3 committed first (`406fcec`); code `abi/agent_ba.py` (`0535011`, 14 tests pass with tests/test_rung1.py).
`python -m benchmarks.rung1 --arms ba_intero ba_frozen d4_intero --seeds 100 ... 109 --tag d3-tuning`
(`results/rung1_world/20261126-185405-d3-tuning`, log `d3_tuning.log`). Random agent on the same layouts: 3.17.

| arm | faints / 1k on | food / 1k on | vs ba_frozen, paired | Q1 -> Q4 faints (improved seeds) | weights at 0 / at w_max | top-5 share of a neuron's sum | motor spikes / step | winner share |
|---|---|---|---|---|---|---|---|---|
| ba_frozen | 3.17 | 0.68 | - | 2.68 -> 3.32 (2/10) | 0% / 0% | 0.015 | 22.4 | 0.73 |
| **ba_intero (B+A)** | 3.22 | 0.65 | better on **3/10**, diff +0.05 +- 0.18 | 3.28 -> 2.90 (7/10) | 22% / 0% | 0.117 | 24.6 | 0.71 |
| d4_intero (no B+A) | 3.40 | 0.52 | better on 3/10, diff +0.23 +- 0.24 | 3.10 -> 3.34 (4/10) | 0% / 0-63% | 0.013 | 96-139 | 0.31-0.36 |

**Gate of D3 step 2 NOT met** (needed: better than ba_frozen on >= 7/10 and a negative mean difference). As
registered, evaluation seeds 0-9 are not spent; the result is recorded as **"B+A does not transfer to the
maze"** (in this configuration).

What changed and what did not:
- B+A removes the maze's unspecific growth: the per-neuron sum stays at birth (32.4 -> 32.8, against 2 344
  without B+A), the winner share stays at 0.71 (0.33 without), motor drive stays at newborn level. So the
  failure mode the bridge bench reproduced is gone in the maze too.
- But no learned input steers the choice. Weights do concentrate (top-5 share 0.015 -> 0.117; 22% of weights
  pushed to 0) yet none reaches w_max, and the summed drive is unchanged (24.6 vs 22.4 motor spikes per step):
  the cap risk written in D3 before the run (sum 32 per motor neuron; 2 neurons per vision channel) is what the
  diagnostics show. Action shares stay at 0.195-0.203.
- Q1 -> Q4 faints fall on 7/10 seeds for B+A (frozen 2/10), but the window-mean is not better than frozen and
  this is a tuning run; it is not taken as evidence of learning.

## Deviation D4 (input-sum target k for A), tuning seeds 100-109, 2026-11-26 - NOT evaluation
Deviation D4 committed first (`7644c08`); code `90fb50a`. `python -m benchmarks.rung1 --arms ba_fix_k4 ba_fix_k8
ba_ceil_k8 ba_ceil_k32 --seeds 100 ... 109 --workers 1 --tag d4-tuning` (`results/rung1_world/20261126-204513-d4-tuning`,
log `d4_tuning.log`). Frozen arm: `ba_frozen` of D3 (3.17). Random agent: 3.17.

| arm | faints / 1k on | food / 1k on | vs ba_frozen, paired | weights at w_max | top-5 share | motor spikes / step | winner share |
|---|---|---|---|---|---|---|---|
| ba_fix_k4 | 3.25 | 0.59 | better on 3/10, diff +0.08 +- 0.13 | 0% | 0.106 | 37 | 0.60 |
| **ba_fix_k8** (lowest mean, chosen) | 3.12 | 0.69 | better on **6/10**, diff -0.05 +- 0.15 | 0% | 0.093 | 54 | 0.50 |
| ba_ceil_k8 | 3.26 | 0.62 | better on 3/10, diff +0.09 +- 0.20 | 0% | 0.108 | 53 | 0.50 |
| ba_ceil_k32 | 3.31 | 0.52 | better on 3/10, diff +0.14 +- 0.29 | 5% | 0.052 | 145 | 0.32 |

**Gate NOT met** (needed >= 7/10 and a negative mean; chosen arm 6/10, -0.05, interval contains 0). Evaluation
seeds 0-9 are not spent. As written in D4 beforehand: a larger sum raises the unspecific drive (37-145 motor
spikes per step against 22) and the winner share falls (0.60 -> 0.32); no input reaches w_max except at k = 32,
where selection is lost. Raising the budget alone does not make any input steer the choice.
