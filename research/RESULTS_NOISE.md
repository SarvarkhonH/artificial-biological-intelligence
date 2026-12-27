# Results: noisy eyes (seeds 820-839)

Protocol: research/PROTOCOL_NOISE.md (2495fcc, before the run). Commands: `python -m benchmarks.learned_maps run3
--sigma 0.005` and `--sigma 0.02` (2026-12-27, 20 fresh mazes, each once per level). Raw: raw_results/noise/.
Gaussian noise of sd sigma (units of max range: 0.05 and 0.2 cells) on every ray distance, every step.
S1 = food in steps 20 000-25 000; then the favourite site is removed; S2 = food in steps 30 000-35 000.

| arm | S1 @0.005 | S2 @0.005 | S1 @0.02 | S2 @0.02 |
|---|---|---|---|---|
| topo3 (learns its own jitter) | 13.3 | 8.6 | 9.15 | 7.05 |
| map (hand-written geometry) | 10.7 | 8.4 | 10.9 | 10.0 |
| dqn | 8.55 | 5.4 | 7.95 | 4.7 |
| random | 3.7 | 2.6 | 3.7 | 2.6 |
| topo2 (exact matching) | 0.0 | 0.0 | 0.0 | 0.0 |

**Registered readings** (paired bootstrap, 95% interval of the mean difference):
1. topo3 vs random: ahead on S1 and S2 at both levels (0.005: +9.6 [6.85, 12.1], +6.0 [3.25, 8.8]; 0.02: +5.45 [2.6, 8.25], +4.45 [1.9, 7.1]).
2. topo3 vs topo2: ahead everywhere (0.005: +13.3, +8.6; 0.02: +9.15, +7.05; all intervals far from 0). topo2 ate
   nothing in any of the 40 lives and is BEHIND random: exact matching is dead under any noise.
3. topo3 vs dqn: 0.005 S1 +4.75 [1.0, 8.35] **ahead**; 0.005 S2 +3.2 [-0.25, 6.45] not shown; 0.02 S1 +1.2 [-2.15, 4.55]
   not shown; 0.02 S2 +2.35 [-0.75, 5.45] not shown.
4. map vs random: ahead everywhere. topo3 vs map: not separable at either level (0.005: +2.6 [-0.05, 5.15], +0.2
   [-2.9, 3.45]; 0.02: -1.75 [-5.05, 1.75], -2.95 [-6.55, 0.95]).

**What this shows.** One learned number — how much its own eyes jitter, measured by standing still for 12 steps —
turns a creature that starves under any noise into one that feeds itself at both noise levels. At 0.05-cell noise it
is still ahead of DQN before the source is removed. At 0.2-cell noise it degrades (S1 13.3 -> 9.15, many lives of
0-7) and is no longer separable from DQN. The hand-written map agent barely degrades with noise, which I did not
expect and have not explained; its place fixing evidently does not depend on exact view equality as much as its
constants suggest.

**Limits.** One maze family; 20 mazes; noise on distances only (ray kinds and the creature's own movements are
exact); the tolerance rule (1.5 x largest jitter, every ray) is hand-given, only its scale is learned; no noise
level between 0.005 and 0.02 or above was measured; energy bill not measured. Nothing here is a claim about
general intelligence.
