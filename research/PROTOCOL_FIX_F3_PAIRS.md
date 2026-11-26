# Protocol — fix bench F3, pair B+A
(pre-registered 2026-11-26, before the code exists and before any run; follow-up named in `PROTOCOL_FIX_F3.md`)

## Why
`research/RESULTS_FIX_F3.md` (run `results/abi_fix_f3/20261126-095236`, commit 51953dd), F3 n = 8, seeds 0-9,
arm `external`: B 5/10 (mean 0.75), A 4/10 (0.77), C 0/10 (0.59); bridge brain without a mechanism 1/10 (0.60).
All three keep n = 0 at 10/10. No single mechanism FIXES n = 8.

## Hypothesis (from the end weights, not shown)
B and A fail in different ways:
- B makes every cue selective, but in 3 of its 5 failures one cue ends near 0 onto BOTH pools (seeds 0, 4, 8), so
  noise channels decide that cue - an exploration collapse (only the chosen pool gets eligibility; negative
  dopamine pushes it down; the right pool is rarely tried).
- A keeps the sum bounded, but a cue still grows onto both pools (seed 1: [3.28, 2.14]) - no selection.
B+A: B supplies selection; A's per-neuron sum restoration lifts the inputs of a motor neuron whose weights were
pushed down, so the collapsed cue gets back into play. B+C is not tested (C alone was null).

## Mechanism — B and A together, each exactly as registered in `PROTOCOL_FIX_F3.md`, no new constant
- B: at the end of each choice window, the eligibility of every plastic synapse onto a non-chosen pool is set to 0.
- A: after every trial (after the dopamine of `outcome`), every motor neuron's plastic input weights are shifted
  by one common amount so their sum returns to its value at birth, then clipped to [0, w_max].
Brain, task, noise channels, schedule, reward and seeds: `abi/fix_f3.py` at 51953dd and `abi/bridge.py` at
d4c49c4, unchanged. All constants: the frozen operant `Config` (17b847e).

## Conditions
`BA/F3_n8/external`, then `BA/F3_n0/external`. No `off` arm (B and A change only plasticity; with plasticity off
the brain is the bridge brain, whose `off` arm is already measured).

## Seeds
Code check on seeds 100-101, n = 8 only (logged, not deciding). The measurement: ONE run of both conditions on
seeds 0-9, listed with its commit in `research/RESULTS_FIX_F3_PAIRS.md`.

## Criteria (fixed now; the same as `PROTOCOL_FIX_F3.md`)
- LEARNED = `correct` (last 100 choices of `learn`) >= 0.80 on >= 8 of 10 seeds.
- B+A FIXES n = 8 when `BA/F3_n8` is LEARNED AND `BA/F3_n0` is still LEARNED.
- `reversal` is reported, does not decide.

## How the result will be read (written before seeing it)
- FIXES: next are n = 32 and n = 128 (same seeds, same rule, one run each, a new line in the results file). One
  that fixes n = 128 goes to the maze as a pre-registered deviation of `PROTOCOL_RUNG1_WORLD.md`.
- Does not fix, but more passes than B alone (> 5/10): the two failure modes are partly complementary; reported,
  not acted on until a new protocol.
- <= 5/10: the pair adds nothing over B; the exploration-collapse reading is wrong or A does not reach it. Next is
  a new protocol aimed at exploration itself, not more mechanisms on the weights.
- In every case: the maze also has rare and delayed reward (bridge F1, F2a breaks); passing here is evidence,
  not proof.
