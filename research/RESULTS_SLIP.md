# Results: an unreliable body (seeds 860-879)

Protocol: research/PROTOCOL_SLIP.md (ccbcf4b, before the run). Commands: `python -m benchmarks.learned_maps run5
--sigma 0.005 --slip {0.03|0.1} [--world arena]` (2026-12-28, 20 fresh worlds, each once per cell). Raw:
raw_results/slip/. Every step and turn scaled by (1 + N(0, slip)); sensor noise sigma 0.005 throughout.
topo3 unchanged (code 2495fcc). S1 = food in steps 20 000-25 000; favourite site removed; S2 = steps 30 000-35 000.

| world, slip | topo3 S1 / S2 | map S1 / S2 | dqn S1 / S2 | random S1 / S2 |
|---|---|---|---|---|
| maze, 3% | 13.0 / 11.0 | 12.0 / 7.55 | 7.35 / 6.9 | 3.4 / 2.8 |
| arena, 3% | 11.7 / 10.75 | 4.05 / 3.3 | 9.15 / 7.25 | 4.3 / 2.05 |
| maze, 10% | 10.75 / 9.9 | 12.2 / 6.15 | 10.6 / 6.4 | 3.0 / 1.9 |
| arena, 10% | 11.8 / 11.75 | 2.2 / 2.65 | 13.25 / 8.6 | 4.05 / 2.7 |

**Registered readings** (paired bootstrap, 95% interval of the mean difference):
- topo3 vs random: ahead in all eight (differences +7.4 to +9.6, every interval above 0).
- topo3 vs dqn: ahead in maze 3% (S1 +5.65 [2.4, 8.75], S2 +4.1 [0.1, 7.85]) and maze 10% S2 (+3.5 [0.1, 6.9]);
  not shown in the other five (arena 3%: +2.55 [-1.75, 6.75], +3.5 [-0.85, 7.55]; maze 10% S1 +0.15 [-3.6, 3.95];
  arena 10%: -1.45 [-5.6, 2.6], +3.15 [-1.3, 7.35]).
- topo3 vs map: ahead in the arena at both levels (3%: +7.65, +7.45; 10%: +9.6, +9.1; intervals above 0) and in
  maze 10% S2 (+3.75 [0.25, 7.15]); not separable in maze 3% and maze 10% S1.

**What this shows.** The unchanged creature still feeds itself when its own steps and turns are unreliable, in both
worlds, even at 10% — my written expectation that it would break at 10% (from five dev worlds) was wrong. But the
lead over DQN mostly disappears: with an unreliable body it is ahead of DQN only in the maze. And its lives are
all-or-nothing: in each cell 4 to 7 of the 20 lives ended with 0-1 food in S1, the rest near the 16 ceiling. The mean
hides a creature that either builds a working map or never does.

**Limits.** Two 15x15 world families; 20 worlds per cell; one sensor-noise level; noise is unbiased and independent
per step (no systematic drift, no slipping on walls); habits hand-given as before; energy bill not measured.
The zero-food lives are not diagnosed. Nothing here is a claim about general intelligence.
