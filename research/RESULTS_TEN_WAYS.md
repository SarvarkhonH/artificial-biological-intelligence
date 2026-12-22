# Results: PROTOCOL_TEN_WAYS.md (62d6349), code 80722f4

`python -m benchmarks.ten_ways run`, seeds 740-744, each once, 27 min on 2 cores, 2026-12-23.
Raw: `raw_results/ten-ways/`, hashes in `RAW_RESULTS_TEN_WAYS_SHA256.txt`.
Food eaten in the last 5 000 steps of one 25 000-step life (ceiling about 50).

| rank | approach | seeds 740-744 | mean food | mean faints | beats random | works here (5/5) |
|---|---|---|---|---|---|---|
| 1 | map (path integration + lattice map + food memory) | 19 16 17 14 14 | 16.0 | 2.0 | 5/5 | yes |
| 2 | cellmap (one map at cell level) | 16 16 17 14 12 | 15.0 | 4.4 | 5/5 | yes |
| 3 | evolved (fixed reflex found by evolution on this maze) | 17 0 17 15 17 | 13.2 | 4.0 | 4/5 | no |
| 4 | dqn (deep Q-network with replay) | 4 8 11 12 17 | 10.4 | 6.8 | 5/5 | yes |
| 5 | reflex (innate smell reflex) | 5 17 5 4 4 | 7.0 | 12.6 | 5/5 | yes |
| 6 | curious (linear RL + novelty bonus) | 3 0 3 0 14 | 4.0 | 14.0 | 2/5 | no |
| 7 | spiking (ABI: STDP x dopamine) | 1 2 7 3 6 | 3.8 | 15.2 | 2/5 | no |
| 8 | episodic (best-return memory) | 5 1 5 3 4 | 3.6 | 18.0 | 3/5 | no |
| - | random (reference) | 2 3 4 3 3 | 3.0 | 17.8 | - | - |
| 9 | lin (linear Sarsa(lambda), reward only) | 2 4 2 5 1 | 2.8 | 14.6 | 2/5 | no |
| 10 | spiking_td (ABI with TD-error dopamine) | 2 2 4 2 1 | 2.2 | 17.6 | 0/5 | no |

**By the registered reading:** four approaches work here: map, cellmap, dqn, reflex. `evolved` misses by one seed
(0 food on 741). The two maps are ahead of dqn on 4/5 and 4/5 seeds (dqn wins seed 744), so by the 5/5 rule the gap
between maps and dqn is not called real; map is ahead of every other learner on 5/5 except evolved.

**What can be said:**
- The approaches that hold a structure of the world (a map), or were shaped for this world (evolution, the innate
  reflex), or replay experience many times (dqn) get food. Learners that adjust weights from reward once per step
  (lin, curious, episodic, spiking, spiking_td) stay at the level of random in a 25 000-step life.
- ABI's spiking brain is at random here with either dopamine signal. For spiking_td this agrees with the two
  500 000-step lives seen on Kaggle (seeds 607, 608, at random); the full Q3 run was never completed.
- dqn is the only general learner (no built-in knowledge of mazes) that works, and it is still improving.

**Limits:** five seeds; one world; one life length. `evolved` was optimised on the very maze it is tested in.
`map` and `cellmap` are hand-written for this kind of world. Ranks 6-10 are not distinguishable from random or
from each other. Nothing here is a claim about general intelligence.
