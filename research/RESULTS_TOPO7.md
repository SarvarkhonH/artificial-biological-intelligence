# Results: topo7 (seeds 880-899)

Protocol: research/PROTOCOL_TOPO7.md (77a8111, before the run). Commands: `python -m benchmarks.learned_maps run6
--sigma 0.005 --slip {0|0.1} [--world arena]` (2026-12-29, 20 fresh worlds, each once per cell). Raw: raw_results/topo7/.
Sensor noise sigma 0.005 throughout. S1 = food in steps 20 000-25 000; favourite site removed; S2 = steps 30 000-35 000.

| world, body | topo7 S1 / S2 | topo3 S1 / S2 | dqn S1 / S2 | random S1 / S2 | lives with S1 <= 1: topo3 / topo7 |
|---|---|---|---|---|---|
| maze, 10% slip | 12.35 / 9.2 | 10.55 / 8.15 | 9.0 / 8.8 | 3.25 / 2.1 | 5 / 0 |
| arena, 10% slip | 16.7 / 15.15 | 13.0 / 13.6 | 13.5 / 8.3 | 3.4 / 2.25 | 4 / 0 |
| maze, steady | 12.75 / 8.95 | 13.0 / 10.65 | 6.7 / 3.8 | 4.05 / 2.65 | 0 / 0 |
| arena, steady | 14.65 / 14.35 | 14.75 / 11.95 | 10.7 / 7.8 | 4.45 / 2.7 | 0 / 0 |

**Registered readings** (paired bootstrap, 95% interval of the mean difference):
1. topo7 vs topo3: ahead only in arena 10% S1 (+3.7 [0.4, 7.3]); not shown in the other seven (maze 10%: +1.8
   [-1.2, 4.9], +1.05 [-2.7, 4.7]; arena 10% S2 +1.55 [-1.15, 4.6]; maze steady: -0.25 [-3.05, 2.5], -1.7 [-5.25, 1.9];
   arena steady: -0.1 [-1.85, 1.75], +2.4 [-0.8, 5.35]).
2. topo7 vs dqn: ahead in six of eight (arena 10%: +3.2 [0.75, 5.7], +6.85 [4.6, 9.05]; maze steady: +6.05 [2.0, 9.7],
   +5.15 [1.65, 8.6]; arena steady: +3.95 [1.15, 6.6], +6.55 [3.8, 9.35]); not shown in maze 10% (+3.35 [-0.35, 7.25],
   +0.4 [-2.9, 3.8]).
3. topo7 vs random: ahead in all eight.
4. Lives with S1 <= 1: topo3 5 and 4 of 20 with the unsteady body, topo7 0 in every cell -> by the registered rule
   the starving lives are **fixed**.

**What this shows.** The diagnosis held on fresh worlds: learning the look-around period from a long spin and
learning whether look-arounds close removes the lives that never got started. The creature is now ahead of DQN in
the arena with an unsteady body, where topo3 was not (RESULTS_SLIP.md). With a steady body topo7 is not separable
from topo3, as expected. Mean gains over topo3 are mostly not established with 20 worlds; what is established is
the disappearance of the zero lives.

**Still weak.** Maze with 10% slip: topo7 is not separable from DQN and many lives sit at 4-8 food. S2 in the maze
with a steady body is no better than topo3 (8.95 vs 10.65, not separable). Lives after the source is removed still
vary from 1 to 25.

**Limits.** Two 15x15 world families, 20 worlds per cell, one sensor-noise level, unbiased independent motor noise.
Hand-given: the 40-turn spin, the 0.98 and 0.8 thresholds, look-around, tolerance rule, hunger threshold, walking to
the learned food signal. Six versions were tried on dev seeds. Energy bill not measured. No claim about general
intelligence.
