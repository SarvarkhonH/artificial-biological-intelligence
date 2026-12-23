# Protocol: creatures that learn their own map — and a test a camper cannot pass

Written 2026-12-23 before the run, after three subagents developed candidates on dev seeds 900-909 only.

**Why a second phase.** On dev seeds `tab` and `topo` reach ~16 food per 5 000 steps by sitting beside ONE food
source (300-step regrowth -> ceiling ~16). The score used so far (ten-ways, dream) therefore cannot tell a camper
from a navigator — CLAUDE.md rule 5 (check the environment with a camper) was not applied to it. That is my mistake
and it weakens the reading "map works because it holds a structure" in RESULTS_TEN_WAYS.md.

**Arms.** `random`; `map` (abi.mapper.MapAgent, hand-written geometry); `dqn` (as in ten-ways); `tab`
(baselines.tabular_model.TabularModel, b32b88f: counting model + value iteration, no backprop); `topo`
(baselines.topo.Topo, b4a46d3: self-built place graph, no weights). `recurrent` (agent/learn-b) is added only if its
dev-seed report is in before the run starts; the list actually run is recorded in the results.

**Life.** Seeds **780-799**, each once. Phase 1: 25 000 steps in the C0 maze. At step 25 000 the food site the
creature ate from most often during steps 20 000-25 000 (ties: lowest index; if it ate nothing: site 0) is switched off
for good. Phase 2: 10 000 more steps with the two remaining sites.

**Scores.** S1 = food in steps 20 000-25 000. S2 = food in steps 30 000-35 000 (after the favourite site is gone).
Also reported: faints in both windows, number of distinct sites eaten from in the S1 window, whole-life food.

**Registered readings** (paired over mazes, bootstrap 10 000 resamples, seed 0, 95% interval of the mean difference;
"ahead" only if the interval excludes 0):
1. Learns to feed itself: arm ahead of random on S1.
2. Survives losing its food source: arm ahead of random on S2.
3. Against the general learner: arm ahead of dqn on S1, on S2.
4. Against the hand-written map: arm vs map on S1, on S2 (reported either way).
No constant is changed after the run; no seed is run twice. Whatever comes out, the claim is limited to this maze
family; topo matches views exactly and this world has no sensor noise.
