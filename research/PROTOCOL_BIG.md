# Protocol: a world four times as large

Written 2026-12-31 before the run. Every result so far is from 15x15 worlds with three food sites.

**World.** `benchmarks.learned_maps.make_big`: 30x30 cells (maze: 451 floor cells on the dev example, arena: 682),
six food sites, six hazards, twelve landmarks; body, senses, physics, regrowth and life length as before; sensor
noise sigma 0.005, steady body. Environment check on dev seeds 900-909 with random and the hand-written map only:
S1/S2 means — big maze: random 2.0/1.3, map 6.8/7.1; big arena: random 2.1/1.2, map 5.5/3.8. The worlds are much
harder than the small ones (map there: about 12-14).

**Creature.** topo12 unchanged (code 40bc8f1). It has never been run in a big world on any seed.

**Test.** Two-phase life (S1 = food in steps 20 000-25 000; favourite site removed; S2 = steps 30 000-35 000) on
**seeds 1200-1239** (a new range, never used), each once per world:
`python -m benchmarks.learned_maps run11 --sigma 0.005 --world {bigmaze|bigarena}`. Arms: random, map, dqn, topo12.

**Registered readings** per world on S1 and S2 (paired bootstrap, 95% interval; "ahead" only if it excludes 0):
topo12 vs random (does it scale at all?); topo12 vs dqn; topo12 vs map (reported either way).
If topo12 is not ahead of random, the reading is "does not scale as it is"; it is then NOT tuned on these seeds.
No constant is changed after the run; no seed is run twice. Life length is unchanged although the world is four
times larger, so less of it can be explored: a failure may mean "needs a longer life", which this test cannot tell.
