# Protocol — expansion layer + direct sensory -> motor pathway, one B+A over both
(pre-registered 2026-11-27, before the code exists and before any run)

## Why
Measured profiles, each on its own:
| brain | bridge base (no extra channels) | bridge F3 n = 128 |
|---|---|---|
| B+A, direct sensory -> motor (`RESULTS_FIX_F3_PAIRS.md`) | fails (0.50, 0.63; seeds 100-101) | 10/10 (seeds 0-9) |
| B+A, sensory -> H -> motor only (`RESULTS_EXPAND.md`) | 10/10 (seeds 100-109) | 0/3 (seeds 100-102) |

Direct fails base because A has no reservoir (80 inputs per motor neuron, birth sum 4). Expansion fails n128
because no H cell is dominated by a cue. Each failure is what the other pathway does not have.

## Hypothesis
With BOTH pathways onto the same motor neurons and ONE mechanism A over the sum of all plastic inputs of a motor
neuron (direct + H), the H synapses are the reservoir the direct cue synapses need on the base task, and the
direct synapses carry the cue on n128 where H cells do not. So the combined brain passes both.

## What is built (no new mechanism, no new constant)
- `abi/expand.py` `Brain(..., direct=True)`: the expansion brain exactly as frozen at fd41565 (HConfig defaults),
  PLUS the bridge brain's sensory -> motor synapses: all-to-all, initial weights U(0, `Config.w_init`), drawn in
  one call from the bridge brain's stream, plastic.
- Plastic set = H -> motor and sensory -> motor. Same dopamine-gated STDP.
- B: after the choice window, eligibility onto every non-chosen pool set to 0 (both pathways).
- A: after every trial, each motor neuron's plastic inputs (both pathways together) shifted by one common amount
  so their SUM returns to its birth value, then clipped to [0, w_max]. One sum per motor neuron, not one per
  pathway (one per pathway would bring back the base-task failure by construction).
- `direct=False` must give the frozen expansion brain bit for bit (test).

## Conditions and order (stop at the first step that clearly fails)
1. Bridge base task, no built extra channels: arms `external` and `off`.
2. Bridge F3 n = 128 (128 built, all active): arm `external`.
3. Only if 1 and 2 pass: the maze (`benchmarks/rung1.py`, 20 000 steps per window), arm `exd_intero` vs
   `exd_frozen`: `MAZE_H` expansion plus the D3 agent's own sensory -> motor synapses, one A per motor neuron.

## Seeds — TUNING seeds only
Seeds 100-109, `--workers 1`, nothing tuned (every constant is already frozen). Evaluation seeds 0-9 are NOT run;
a pass licenses a separate one-run evaluation protocol.

## Criteria (fixed now, same as `PROTOCOL_EXPAND.md`)
- Bridge step passes: `correct` (last 100 of `learn`) >= 0.80 on >= 8/10 seeds; `off` mean <= 0.60, no seed >= 0.80.
  `reversal` reported, does not decide.
- Maze step passes: `exd_intero` fewer faints / 1k (smell on) than `exd_frozen` on >= 7/10 seeds AND negative mean
  paired difference.
- Reported for every life: mean weight cue -> correct / wrong pool for each pathway, share of the motor neuron's
  sum held by the direct pathway at the end, H active fraction.

## How the result will be read (written before seeing it)
- 1 and 2 pass: the two pathways are complementary as hypothesised; next is step 3.
- 1 passes, 2 fails: H noise synapses crowd out the direct cue (look at the direct share of the sum).
- 1 fails: the H reservoir does not flow to the direct cue synapses (look at direct cue weights) - stop.
- Maze fails: the bottleneck in the maze is not reservoir or crowding; left candidates are delayed reward (critic,
  `exp/critic`) and credit over chains of actions.
