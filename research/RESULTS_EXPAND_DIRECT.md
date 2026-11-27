# Results — expansion layer + direct pathway, one B+A over both
Protocol `research/PROTOCOL_EXPAND_DIRECT.md` (72db1ba); code `abi/expand.py` `direct=True` + tests (ae0a0fe,
6 tests pass). Tuning seeds 100-109 only; evaluation seeds 0-9 not run. Nothing tuned (HConfig frozen at fd41565).

## Step 1 — bridge base task, no built extra channels
`python -m abi.expand --seeds 100 ... 109 --conds base --arms external off --workers 1 --direct --tag direct-step1-base`
(`results/abi_expand/20261127-143021-direct-step1-base`, `direct_step1_base.log`)
- external: learn mean **0.98**, >= 0.80 on **10/10** (.99 .97 .99 .98 .99 1.00 .98 .97 1.00 .97)
- off: mean 0.50, 0/10 (max 0.54).
- End: direct cue weights A [~2.7, 0.00], B [0.00, ~2.7]; H -> motor weights 0.00 (94-98% at 0); direct share
  of each motor neuron's sum 1.00.

## Step 2 — bridge F3 n = 128
`python -m abi.expand --seeds 100 ... 109 --conds F3_n128 --arms external --workers 1 --direct --tag direct-step2-n128`
(`results/abi_expand/20261127-150612-direct-step2-n128`, `direct_step2_n128.log`)
- external: learn mean **0.94**, >= 0.80 on **10/10** (.95 .98 .89 .93 .96 .95 .94 .97 .99 .82); reversal 0.85-0.98.
- End: direct cue weights ~3.5-4.0 onto the correct pool, <= 0.01 onto the wrong one; direct share 0.92-1.00.

## Comparison (all bridge, B+A)
| brain | base | F3 n128 |
|---|---|---|
| direct only | fails (0.50, 0.63; seeds 100-101) | 10/10 (seeds 0-9) |
| H only | 10/10, 0.89 | 0/3 |
| **direct + H, one A** | **10/10, 0.98** | **10/10, 0.94** |

## Reading (as registered: "1 and 2 pass: the two pathways are complementary")
Both steps pass. But the mechanism is narrower than "two complementary representations": on both tasks H's
weights onto motor go to 0 and the direct pathway carries everything. H acts as a weight reservoir for A, not as
a code. In the maze a reservoir already existed (D3: 648 inputs per motor neuron) and B+A still did not steer, so
this result does not predict a maze pass. Next as registered: step 3 (maze, tuning seeds), only on the owner's yes.

## Step 3 — the maze (tuning seeds 100-109; NOT an independent evaluation: D3/D4 were also run on these seeds)
Code 3759638 (arms `exd_intero` / `exd_frozen`, committed before the run; 13 tests pass).
`python -m benchmarks.rung1 --arms exd_intero exd_frozen --seeds 100 ... 109 --workers 2 --tag exd-step3`
(`results/rung1_world/20261127-170904-exd-step3`, `exd_step3.log`). Same runner, worlds, layouts, seeds and
20 000 steps per window for both arms; the frozen arm has the same wiring with plasticity off.

| seed | faints/1k on: learn | frozen | diff | random | off: learn | frozen | food/1k on: learn / frozen | faints by quarter on, learn | frozen |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 3.50 | 3.45 | +0.05 | 2.95 | 3.70 | 3.25 | 0.55 / 0.55 | 3.6 3.2 3.0 4.2 | 3.2 3.8 3.6 3.2 |
| 101 | 3.40 | 3.60 | -0.20 | 3.10 | 3.05 | 3.10 | 0.35 / 0.35 | 3.0 3.2 3.8 3.6 | 3.0 4.0 3.8 3.6 |
| 102 | 3.55 | 3.45 | +0.10 | 2.90 | 3.45 | 3.25 | 0.55 / 0.60 | 3.8 3.8 3.6 3.0 | 3.0 3.4 3.4 4.0 |
| 103 | 3.30 | 3.00 | +0.30 | 3.10 | 3.85 | 4.05 | 0.70 / 0.75 | 3.4 3.2 2.8 3.8 | 2.8 3.0 4.0 2.2 |
| 104 | 3.50 | 3.15 | +0.35 | 3.60 | 3.30 | 3.30 | 0.45 / 0.75 | 3.2 3.0 4.0 3.8 | 3.0 2.4 3.4 3.8 |
| 105 | 3.50 | 3.15 | +0.35 | 3.20 | 3.35 | 3.60 | 0.30 / 0.65 | 3.8 3.6 3.2 3.4 | 2.8 3.6 3.2 3.0 |
| 106 | 3.30 | 3.35 | -0.05 | 3.50 | 3.55 | 3.30 | 0.45 / 0.55 | 3.4 3.2 3.4 3.2 | 3.4 2.8 3.8 3.4 |
| 107 | 3.35 | 3.30 | +0.05 | 2.65 | 3.35 | 2.75 | 0.50 / 0.55 | 3.0 3.4 3.4 3.6 | 2.2 3.6 3.6 3.8 |
| 108 | 3.50 | 3.55 | -0.05 | 3.55 | 3.30 | 3.05 | 0.30 / 0.40 | 3.6 3.6 3.6 3.2 | 3.2 3.2 4.2 3.6 |
| 109 | 2.10 | 3.40 | -1.30 | 3.20 | 3.10 | 3.35 | 1.70 / 0.65 | 2.2 1.8 2.4 2.0 | 3.0 4.2 2.4 4.0 |

**Verdict: FAILS** the registered criterion. Learning arm better than frozen on **4/10** seeds (need >= 7);
mean paired difference -0.04 (negative only because of seed 109; without it +0.16). Same class as D3 (3/10).

## Why it failed — diagnostics from this run (no new run, no new mechanism)
- No learning curve: faints by quarter do not fall in the learning arm on any seed except 109, which is already
  good in its first quarter (2.2) - consistent with a lucky early bias, not progressive learning.
- What plasticity did change is unspecific: motor spikes per step 23 -> 46-51, winner share 0.73 -> 0.52-0.56
  (choices become LESS decisive), and `forward` is chosen less (window on: e.g. 3761 vs 4011; seed 109 3233).
  No input took over a motor neuron: top-5 inputs hold 6-14% of a neuron's sum, no weight at w_max.
- Unlike the bridge, H does not empty out: direct share 0.40-1.00 across seeds.
- Reward is rare, punishment is not: food 0.3-0.7 per 1000 steps (~6-14 meals per 20 000-step window), while
  bumps are 105-143 per 1000 steps (about one every 8 steps; checked from `world.stats`). The eligibility trace
  (tau_c 200 ms = 10 world steps of 20 ms) is shorter than the chain of moves that leads to a meal. Total positive
  and negative dopamine are almost equal (e.g. seed 100: +214 / -219), so with a reward baseline the net learning
  signal is small and dominated by bumps; that fits `forward` being suppressed. Not checked: how much of the
  positive dopamine is food vs. baseline rebound.
  CORRECTION (2026-11-27, while writing `PROTOCOL_MAZE_SIGNAL.md`): `da_pos` / `da_neg` are summed AFTER the
  baseline is subtracted, so near-equality is by construction and is not evidence about the balance. From the
  constants the RAW balance is ~-5 to -7 (bumps) vs ~+0.05 to +0.2 (food) per 1000 steps - an estimate, to be
  measured under that protocol.
- Reading, as registered: the maze bottleneck is not reservoir or input crowding (both are now fixed on the bridge
  and the maze still fails). Remaining candidates: rare and delayed reward / credit over chains of actions. This is
  a hypothesis from the diagnostics, not a tested result.
