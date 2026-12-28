# Results: another world — open arena (seeds 840-859)

Protocol: research/PROTOCOL_ARENA.md (e4b65ce, before the run). Commands: `python -m benchmarks.learned_maps run4`
and `run4 --sigma 0.005` (2026-12-28, 20 fresh arenas, each once per level). Raw: raw_results/arena/.
topo3 (code 2495fcc) had never been run in an arena and was not changed for it.
S1 = food in steps 20 000-25 000; then the favourite site is removed; S2 = food in steps 30 000-35 000.

| arm | S1, no noise | S2, no noise | S1, sigma 0.005 | S2, sigma 0.005 | whole-life food (no noise / noise) |
|---|---|---|---|---|---|
| topo3 | 13.65 | 13.3 | 15.85 | 15.35 | 90.25 / 95.75 |
| map (hand-written geometry) | 14.3 | 13.9 | 4.8 | 8.25 | 67.9 / 40.55 |
| dqn | 7.85 | 4.05 | 8.0 | 4.95 | 39.35 / 39.3 |
| random | 2.7 | 2.85 | 2.7 | 2.85 | 23.75 / 23.75 |

**Registered readings** (paired bootstrap, 95% interval of the mean difference):
1. Transfers — topo3 vs random: ahead on all four (no noise: +10.95 [8.9, 12.65], +10.45 [7.95, 12.65];
   noise: +13.15 [11.75, 14.65], +12.5 [11.2, 13.65]).
2. topo3 vs dqn: ahead on all four (no noise: +5.8 [2.9, 8.5], +9.25 [6.9, 11.45]; noise: +7.85 [5.1, 10.5],
   +10.4 [8.85, 11.95]).
3. topo3 vs map: no noise — not separable (-0.65 [-4.1, 2.95], -0.6 [-2.9, 1.95]); with noise — topo3 ahead
   (+11.05 [8.2, 13.65], +7.1 [4.45, 9.75]).

**What this shows.** The learned place graph is not a maze-only method: unchanged, in a world it had never seen, it
feeds itself, keeps feeding itself after its favourite source is removed (13.65 -> 13.3; in the maze topo2 dropped
14.9 -> 11.1), and is ahead of DQN everywhere. With noisy eyes it is also ahead of the hand-written map agent,
which collapses in the noisy arena (14.3 -> 4.8) although it barely suffered from the same noise in the maze.

**Not explained.** topo3 scored higher with noise than without (15.85 vs 13.65 on S1). The two levels were run on
the same arenas; I have no mechanism for this and it may be chance or an effect of the wider tolerance. The map
agent's opposite behaviour in maze and arena under noise is also unexplained.

**Limits.** Two world families now (maze, arena), both 15x15 grids with the same body and the same 3 food sites;
20 worlds each; one noise level here; noise on distances only, movements exact; the creature's habits (look-around,
tolerance rule, hunger threshold, walk to the learned food signal) are hand-given. Energy bill not measured.
Nothing here is a claim about general intelligence.
