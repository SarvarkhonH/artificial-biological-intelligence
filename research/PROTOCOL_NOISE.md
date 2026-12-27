# Protocol: noisy eyes — does the learned map survive when no two looks are equal?

Written 2026-12-27 before the run. topo/topo2 recognise a place by EXACT equality of views, which only works in a
noise-free world (limit stated in RESULTS_TOPO2.md). Here every ray distance the creature receives gets Gaussian
noise, sd `sigma` in units of the maximum range (10 cells), fresh every step, clipped to [0, 1]; ray kinds are not
disturbed. Every arm gets the same noise stream for a given maze.

`topo3` = `Topo(L, seed, tour=True, calibrate=12)`: before anything else it stands still for 12 steps, measures how
much its own view jitters, and from then on calls two views "the same" when every ray differs by less than 1.5 x the
largest jitter it saw. Nothing else differs from topo2. With no noise the tolerance stays at topo2's value.

Dev seeds 900-904 only (five mazes): topo2 got 0 food at sigma 0.002 and 0.005 (every life); topo3 got S1/S2 means
16.2/12.6 at 0.002, 12.6/10.6 at 0.005, and (with an averaging rule since removed) 12.4/12.2 at 0.01. One extra
rule was tried and dropped (averaging repeated looks at a known place: no gain at 0.005). sigma 0.02 was never tried.

**Test.** PROTOCOL_LEARNED_MAPS.md's two-phase life (S1, then favourite site removed, S2) on fresh **seeds 820-839**,
each once per level, at **sigma 0.005** and **sigma 0.02** (0.05 and 0.2 cells):
`python -m benchmarks.learned_maps run3 --sigma 0.005` and `--sigma 0.02`. Arms: random, map, dqn, topo2, topo3.

**Registered readings**, per level, on S1 and S2 (paired bootstrap, 95% interval, "ahead" only if it excludes 0):
1. topo3 vs random — does it still feed itself?
2. topo3 vs topo2 — does learning its own jitter matter?
3. topo3 vs dqn.
4. map vs random and topo3 vs map (the hand-written map also matches exactly; reported either way).
No constant is changed after the run; no seed is run twice. Limits: one maze family; noise only on distances, not on
ray kinds or on the creature's own movements; 20 mazes.
