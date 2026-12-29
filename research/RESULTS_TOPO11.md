# Results: topo11 (seeds 710-719, 730-739)

Protocol: research/PROTOCOL_TOPO11.md (4e4fc7b, before the run). Commands: `python -m benchmarks.learned_maps run8
--sigma 0.005 --slip {0|0.1} [--world arena]` (2026-12-29, 20 unused worlds, each once per cell). Raw: raw_results/topo11/.

| world, body | topo11 S1 / S2 | topo9 S1 / S2 | dqn S1 / S2 | random S1 / S2 | lives with S2 <= 3: topo9 / topo11 |
|---|---|---|---|---|---|
| maze, steady | 15.3 / 11.35 | 11.3 / 9.15 | 10.85 / 7.0 | 3.8 / 2.05 | 5 / 3 |
| arena, steady | 16.55 / 14.5 | 14.9 / 13.05 | 10.85 / 6.45 | 4.4 / 2.7 | 1 / 0 |
| maze, 10% slip | 10.35 / 8.55 | 13.7 / 12.55 | 7.95 / 7.55 | 3.35 / 2.3 | 1 / 6 |
| arena, 10% slip | 14.15 / 12.9 | 15.75 / 14.8 | 14.15 / 8.7 | 3.7 / 2.5 | 0 / 0 |

**Registered readings** (paired bootstrap, 95% interval of the mean difference):
- topo11 vs topo9, steady body: **ahead** on S1 in the maze (+4.0 [0.95, 7.0]) and the arena (+1.65 [1.0, 2.3]);
  S2 not shown (+2.2 [-1.05, 5.5], +1.45 [-0.75, 3.7]).
- topo11 vs topo9, unsteady body: **behind** in the maze on S1 (-3.35 [-5.25, -1.5]) and S2 (-4.0 [-6.5, -1.5]) and in
  the arena on S1 (-1.6 [-3.25, -0.1]); arena S2 not shown (-1.9 [-4.05, 0.1]).
- topo11 vs dqn: ahead in maze steady (S1 +4.45 [1.45, 7.45], S2 +4.35 [0.35, 8.15]), arena steady (+5.7 [2.55, 8.6],
  +8.05 [6.15, 9.95]) and arena 10% S2 (+4.2 [1.55, 6.55]); not shown in maze 10% (+2.4, +1.0) and arena 10% S1 (0.0).
- topo11 vs random: ahead in all eight.

**What this shows.** The diagnosis was right for a steady body: with the food-seeking fixes and the self-correcting
regrow time the creature is ahead of topo9 before the source is removed in both worlds, and in the steady maze it is
now ahead of DQN on both scores (topo9 was not on S2). But the same changes make it WORSE when its steps and turns are
unreliable — a loss I registered as possible for the arena and did not expect in the maze, where ten dev worlds had
pointed the other way. The S2 problem in the maze (all-or-nothing lives) is reduced, not removed: 3 of 20 lives still
end with almost nothing, and the S2 gain over topo9 is not established.

**Not explained.** Why the walk towards food and the early probing hurt with an unsteady body. A likely cause, not
tested: the walk assumes a turn slides the view by a fixed number of rays, and every unsuccessful walk ends in a
look-around.

**Standing of the creatures.** Steady body: topo11 is the best measured. Unsteady body: topo9 is. No single version
is best everywhere. The creature already learns whether its body is steady; using the new behaviours only then is
the obvious next version and has NOT been tested.

**Limits.** Two 15x15 world families; 20 worlds per cell; one sensor-noise level; many hand-given rules and
constants (150-step pause, 1.2x eating range, four blind steps, energy 0.5 probe). Ten dev worlds misled twice in
this project; dev comparisons below 20 worlds should not be trusted. Energy bill not measured. No claim about
general intelligence.
