# Protocol: another world — does the learned map work outside the maze?

Written 2026-12-28 before the run. Every result so far is from one maze family; topo's habits (look-around ring,
"go forward only where the view is mirror-symmetric in the middle") were chosen on mazes.

**World.** `benchmarks.learned_maps.make_arena`: the C0 world with the maze replaced by an open 15x15 arena with
scattered blocks (obstacle density 0.12); same body, senses, physics, 3 food sites, 3 hazards, 6 landmarks.
Environment check on dev seeds 900-909 with random and the hand-written map only (S1/S2 means: random 3.3/3.7,
map 10.8/13.2). **topo3 has never been run in the arena, on any seed, and is not changed for it** (code 2495fcc).

**Test.** The two-phase life of PROTOCOL_LEARNED_MAPS.md (S1; favourite site removed; S2) on fresh **seeds 840-859**,
each once per level, with sensor noise sigma 0 and sigma 0.005:
`python -m benchmarks.learned_maps run4` and `run4 --sigma 0.005`. Arms: random, map, dqn, topo3.

**Registered readings**, per level, on S1 and S2 (paired bootstrap, 95% interval, "ahead" only if it excludes 0):
1. Transfers: topo3 ahead of random.
2. topo3 vs dqn. 3. topo3 vs map (reported either way).
If topo3 is not ahead of random, the reading is "the learned map so far is a maze method"; the creature is then NOT
tuned on these seeds. No constant is changed after the run; no seed is run twice.
