# Protocol — fix bench for the crowded-input break (bridge F3)
(pre-registered 2026-11-26, before the code exists and before any run)

## Why
Bridge bench, F3, seeds 0-9, arm `external` (`results/abi_bridge/eval_0-9.log`, the run is still going for the
other factors): n = 0 extra noise channels LEARNED 10/10 (mean `correct` 0.97); n = 8 1/10 (0.60); n = 32 0/10;
n = 128 0/10. The maze has about 70 active channels per step, so crowded input alone is a sufficient cause of the
maze failure (as read by the bridge protocol). The bridge protocol says where learning stops, not how to fix it.
This protocol tests fixes.

## What the existing data already shows (tuning seeds 100-109, `results/abi_bridge/20261125-181138-tuning`)
At n = 8 the noise-channel weights barely move (mean 0.07-0.27 from 0.05). The failing seeds instead have ONE
cue strong onto BOTH pools (seed 101: cue B -> [3.01, 3.09]; seed 104: [2.43, 3.88]; seed 109: [3.96, 4.00]).
Reading (a hypothesis, not shown): the extra drive makes the losing pool spike during the cue too, the
pre-before-post eligibility builds on cue -> losing pool as well, and the reward potentiates both. Learning is
then growth, not selection - the same end state as the maze tuning log ("weights grew on all inputs to all pools").

## Mechanisms — each added ALONE to the frozen bridge brain; one constant each, fixed now, never tuned
| id | mechanism | biology | exact rule |
|---|---|---|---|
| B | efference-copy gate | an eligibility tag needs a copy of the executed action (Fee 2012, basal ganglia RL with efference copy) | at the end of each choice window, the eligibility of every plastic synapse onto a pool other than the chosen one is set to 0 |
| A | heterosynaptic normalisation | synaptic scaling / heterosynaptic plasticity keeps the total input of a neuron bounded (Turrigiano 2008; Royer & Pare 2003) | after every trial, for every motor neuron, all its plastic input weights are shifted by the same amount so their sum returns to its value at birth; then clipped to [0, w_max] |
| C | divisive input normalisation | Carandini & Heeger 2012 | current into a lit input channel = gain x (1 + s) / (s + number of lit channels), s = 1. With only the cue lit the factor is 1, i.e. identical to the bridge brain |

All other constants: the frozen operant `Config` (commit 17b847e). The noise channels, schedule, reward and seeds
come from the bridge bench unchanged (`abi/bridge.py` at d4c49c4). Mechanisms are not combined in this protocol.

## Conditions and arms
For each mechanism X in (B, A, C): `X/F3_n8` and `X/F3_n0`, arm `external`. Arm `off` only for C at n = 8 (A and B
do nothing without plasticity; C changes the input, so it needs its own chance check).
Order of the measurement: all n = 8 lives first (B, A, C), then the n = 0 lives.

## Seeds
Code is checked on seeds 100-101 only (logged, not deciding). The measurement is ONE run of every condition on
seeds 0-9, listed with its commit in `research/RESULTS_FIX_F3.md`.

## Criteria (fixed now; the same as the bridge bench)
- LEARNED = `correct` (last 100 choices of `learn`) >= 0.80 on >= 8 of 10 seeds, arm `external`.
- Mechanism X FIXES n = 8 when `X/F3_n8` is LEARNED AND `X/F3_n0` is still LEARNED (the fix must not break the
  base task). For C also: `C/F3_n8/off` below 0.80 on >= 9 of 10 seeds.
- `reversal` is reported, does not decide.

## How the result will be read (written before seeing it)
- A mechanism that FIXES n = 8 goes next to n = 32 and n = 128 (same seeds, same rule, one run each; a new line in
  the results file, no new protocol needed). One that fixes n = 128 is carried to the maze as a new
  pre-registered deviation of `PROTOCOL_RUNG1_WORLD.md`.
- None fixes n = 8: the hypothesis above is wrong or incomplete; next are pairs (B+A, B+C), as a new protocol.
- Whatever passes here is evidence for the maze, not proof: the maze also has rare reward, delayed reward and
  five actions (bridge F1, F2, F4, still being measured).
