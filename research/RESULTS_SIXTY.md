# Results: sixty worlds per cell (seeds 1100-1159)

Protocol: research/PROTOCOL_SIXTY.md (c3171b0, before the run). Commands: `python -m benchmarks.learned_maps run10
--sigma 0.005 --slip {0|0.1} [--world arena]` (2026-12-30, 60 new worlds, each once per cell; 960 lives; creatures
unchanged, code 40bc8f1). Raw: raw_results/sixty/. The session's worker restarted during the run; the run itself
continued and every cell holds 240 lives, each once.

S1 = food in steps 20 000-25 000; favourite site removed; S2 = food in steps 30 000-35 000. Sensor noise 0.005.

| world, body | topo12 S1 / S2 | topo9 S1 / S2 | dqn S1 / S2 | random S1 / S2 | share of lives with S2 <= 3: topo12 / dqn |
|---|---|---|---|---|---|
| maze, steady | 15.28 / 11.37 | 13.27 / 11.57 | 8.65 / 6.53 | 3.38 / 2.45 | 0.17 / 0.38 |
| arena, steady | 16.17 / 14.18 | 15.55 / 13.98 | 10.22 / 6.60 | 3.68 / 2.80 | 0.02 / 0.28 |
| maze, 10% slip | 13.78 / 11.77 | 13.82 / 11.80 | 8.47 / 7.50 | 3.08 / 2.58 | 0.05 / 0.35 |
| arena, 10% slip | 16.65 / 15.30 | 16.63 / 15.47 | 12.48 / 9.48 | 4.12 / 2.95 | 0.00 / 0.05 |

**Registered readings** (paired bootstrap, 95% interval of the mean difference in food):
1. topo12 vs dqn — **ahead in all eight**: maze steady +6.63 [4.57, 8.58], +4.83 [2.9, 6.72]; arena steady +5.95
   [4.55, 7.32], +7.58 [6.33, 8.78]; maze 10% +5.32 [3.52, 7.1], +4.27 [2.13, 6.3]; arena 10% +4.17 [2.58, 5.78],
   +5.82 [4.65, 6.95].
   topo12 vs random — ahead in all eight (+8.9 to +12.5).
   topo12 vs topo9 — ahead only in maze steady S1 (+2.02 [0.67, 3.4]); arena steady S1 +0.62 [-0.13, 1.37] not shown;
   the other six within a fraction of one food of zero (with an unsteady body topo12 IS topo9).
2. Pooled over the four cells (240 world-cell pairs): topo12 15.47 vs dqn 9.95 on S1, +5.52 [4.67, 6.36];
   13.15 vs 7.53 on S2, +5.62 [4.78, 6.45].
3. Lives ending S2 with almost nothing: topo12 17% in the steady maze, 5% in the unsteady maze, 2% and 0% in the
   arenas; dqn 38%, 35%, 28%, 5%.

**What this settles.**
- A creature with no backprop, no weights and no maze geometry written in is ahead of DQN in every condition tested,
  before and after its food source is removed, with intervals far from zero. The 20-world runs where this was "not
  shown" (unsteady maze; S2 in the steady maze) were under-powered, not contrary.
- topo12's gain over topo9 is real but small and local: about 2 food before the source is removed in the steady
  maze. The larger gains suggested by 20 worlds (RESULTS_TOPO11.md: +4.0; RESULTS_TOPO12.md arena: +3.6) shrink to
  +2.0 and +0.6 here. The food-seeking and probing fixes did NOT improve life after the source is removed (S2
  -0.2 [-2.28, 1.83] in the steady maze): the problem they were built for is not solved.

**Still weak.** In the steady maze one life in six ends with almost nothing after the source goes. S2 in the mazes
is about 11.5 against 14-15 in the arenas.

**Limits.** Two 15x15 world families with the same body and three food sites; one sensor-noise level; unbiased
independent motor noise; many hand-given rules and thresholds in the creature; DQN is one baseline with one
untuned setting and a 25 000-step life, not the best a gradient learner could do. Energy bill not measured.
No claim about general intelligence.
