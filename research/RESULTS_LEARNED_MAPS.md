# Results: creatures that learn their own map (seeds 780-799)

Protocol: research/PROTOCOL_LEARNED_MAPS.md (ae8edf8, before the run). Command: `python -m benchmarks.learned_maps run`
(2026-12-23, 20 mazes, each once; arms random, map, dqn, tab, topo — `recurrent` was not included: its dev report
arrived after the run started, and on dev seeds 900-909 it did not beat dqn, 7.7 vs 8.0). Raw: raw_results/learned-maps/.

S1 = food in steps 20 000-25 000. Then the creature's favourite food site is removed. S2 = food in steps 30 000-35 000.

| arm | S1 mean | S2 mean | faints S1 | faints S2 | sites used in S1 | whole-life food |
|---|---|---|---|---|---|---|
| topo (learned place graph, no weights) | 14.6 | 7.1 | 1.9 | 10.8 | 1.05 | 73.7 |
| map (hand-written geometry) | 11.8 | 11.75 | 7.0 | 6.95 | 1.75 | 80.9 |
| tab (counting model + value iteration) | 10.65 | 6.05 | 7.1 | 12.85 | 1.2 | 50.8 |
| dqn | 9.7 | 7.05 | 6.95 | 10.85 | 1.25 | 50.65 |
| random | 3.75 | 2.9 | 16.9 | 17.45 | 1.65 | 22.35 |

**Registered readings** (paired bootstrap, 95% interval of the mean difference in food):
1. Learns to feed itself (S1, vs random): topo +10.85 [8.8, 12.6] yes; map +8.05 [5.7, 10.2] yes; tab +6.9 [4.2, 9.65] yes; dqn +5.95 [3.0, 8.45] yes.
2. Survives losing its source (S2, vs random): map +8.85 [6.8, 10.8] yes; topo +4.2 [1.0, 7.55] yes; dqn +4.15 [1.2, 7.45] yes; tab +3.15 [0.55, 5.95] yes.
3. Against dqn: topo S1 +4.9 [1.8, 7.95] **ahead**; topo S2 +0.05 [-4.8, 4.8] not shown; tab S1 +0.95 [-3.1, 5.05] not shown; tab S2 -1.0 [-5.25, 3.3] not shown.
4. Against map: topo S1 +2.8 [0.0, 5.45] not shown (interval touches 0); topo S2 -4.65 [-7.75, -1.4] **behind**; tab S1 -1.15 [-4.75, 2.5] not shown; tab S2 -5.7 [-8.9, -2.3] **behind**; map vs dqn S1 +2.1 [-0.5, 4.65] not shown, S2 +4.7 [1.4, 7.85] ahead.

**What this shows.**
- For the first time a creature with nothing about the maze's geometry written in (topo) is ahead of DQN on fresh
  mazes in the ordinary score, and it uses no backprop and no weights. 18 of 20 lives sit at 15-17.
- But topo is a camper: it eats from 1.05 sites on average, and when that site is removed its food halves
  (14.6 -> 7.1) and it is no better than dqn. On 7 of 20 mazes it got 0 food in the S2 window. The hand-written map
  keeps its level (11.8 -> 11.75). So the S1 lead is "finds one source and returns to it reliably", not navigation
  among several sources.
- tab is bimodal (about 16 or about 2) and not separable from dqn.
- Every learner still beats random after losing its source.

**Limits.** One maze family, 20 mazes, one life length. topo's perception habits are hand-given (look-around ring,
exact view matching, mirror-symmetric exit rule chosen with privileged state on dev seeds 900-901) and it would not
recognise places under sensor noise (not tested). tab's coarse coding is hand-designed and was tuned over 28
settings on dev seeds. Energy bill not measured. Which site was removed depends on each creature's own behaviour, so
phase 2 is not the identical world for every arm. No claim about general intelligence.
