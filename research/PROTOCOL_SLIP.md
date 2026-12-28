# Protocol: an unreliable body — steps and turns that are never exactly the same

Written 2026-12-28 before the run. So far the body moved exactly (0.4 cells, 30 degrees). Here every forward step
and every turn is scaled by (1 + N(0, slip)), drawn fresh each step, on top of sensor noise sigma 0.005. Headings
and positions then drift off any lattice, so "the view returns after 12 right turns" is no longer exactly true.

**Creature.** topo3 unchanged (code 2495fcc; it calibrates only its eyes, standing still). Dev seeds 900-904 only,
five worlds each, unchanged creature — S1/S2 means: maze slip 0.01 11.0/9.8, 0.03 13.2/12.0, 0.10 7.6/8.8;
arena slip 0.01 15.2/10.8, 0.03 17.0/13.8, 0.10 2.8/4.0. Nothing was tuned. Expectation written down in advance:
it holds at 3% and breaks at 10%, worst in the arena.

**Test.** Two-phase life (S1; favourite site removed; S2), fresh **seeds 860-879**, each once per cell of
{maze, arena} x {slip 0.03, slip 0.10}, sigma 0.005 throughout:
`python -m benchmarks.learned_maps run5 --sigma 0.005 --slip S [--world arena]`. Arms: random, map, dqn, topo3.

**Registered readings** per cell, on S1 and S2 (paired bootstrap, 95% interval, "ahead" only if it excludes 0):
topo3 vs random; topo3 vs dqn; topo3 vs map (reported either way).
No constant is changed after the run; no seed is run twice. A failure at 10% is reported as a failure and the
creature is not tuned on these seeds.
