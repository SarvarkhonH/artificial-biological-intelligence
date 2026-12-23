# Protocol: topo2 — the camper learns to look for another source

Written 2026-12-24 before the run. RESULTS_LEARNED_MAPS.md: topo led on S1 but halved on S2 (favourite source removed).
`topo2` = `Topo(L, seed, tour=True)`, developed on dev seeds 900-909 only, five versions (three failed there):
1. trips to unexplored exits during the wait for regrowth — worse (fainted on the way); dropped.
2. back-off for a source that stays empty — broke phase 1 (counted the first wait as failures).
3. count a source as empty only after its learned regrow time — phase 1 restored, phase 2 unchanged.
4. with no live source known, walk towards the ray kind it learned vanishes when eating works — little change.
5. a source not eaten from for three regrow times is no longer "mine"; when hungry with no reachable food, try every
   direction instead of waiting — dev seeds: S1 mean 16.4, S2 mean 15.1 (old topo on the same seeds: 15.6 and 6.6).
Diagnosis behind 5 (dev seed 907): after the source went, the creature stood still for 41% of the steps, because
remembered food places in other pieces of its map counted as "known food" although it had no path to them.
These dev numbers were tuned and measured on the same mazes and are not a result.

**Test.** Exactly PROTOCOL_LEARNED_MAPS.md (phase 1 25 000 steps, favourite site removed, phase 2 10 000 steps;
S1, S2) on fresh **seeds 800-819**, each once. Arms: random, map, dqn, topo, topo2.
`python -m benchmarks.learned_maps run2`.

**Registered readings** (paired bootstrap as before, 95% interval of the mean difference, "ahead" only if it excludes 0):
1. topo2 vs topo on S2 (the point of the change) and on S1 (must not get worse).
2. topo2 vs dqn on S1 and S2.
3. topo2 vs map on S1 and S2 (reported either way).
No constant is changed after the run; no seed is run twice. Limits as in RESULTS_LEARNED_MAPS.md: one maze family,
exact view matching in a noise-free world, hand-given perception habits.
