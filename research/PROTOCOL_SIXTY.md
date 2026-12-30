# Protocol: sixty worlds per cell — a measurement strong enough to settle the open comparisons

Written 2026-12-30 before the run. With 20 worlds per cell two registered runs disagreed about topo11 vs topo9
(RESULTS_TOPO11.md, RESULTS_TOPO12.md) and differences of about 2 food could not be established. Nothing about the
creatures is changed (code 40bc8f1).

**Test.** Two-phase life (S1 = food in steps 20 000-25 000; favourite site removed; S2 = food in steps 30 000-35 000)
on **seeds 1100-1159** (a new range, never used), each once per cell of {maze, arena} x {slip 0, slip 0.10}, sensor
noise sigma 0.005: `python -m benchmarks.learned_maps run10 --sigma 0.005 --slip S [--world arena]`.
Arms: random, dqn, topo9, topo12 (topo11 is left out: topo12 behaved as topo11 in every steady life of RESULTS_TOPO12).

**Registered readings** (paired bootstrap over worlds, 10 000 resamples, seed 0, 95% interval of the mean
difference; "ahead"/"behind" only if it excludes 0):
1. Per cell, S1 and S2: topo12 vs dqn, topo12 vs topo9, topo12 vs random.
2. Pooled over the four cells (each world-cell pair one unit, 240 units), S1 and S2: topo12 vs dqn.
3. Per cell: share of lives with S2 <= 3 for topo9, topo12, dqn.
No constant is changed after the run; no seed is run twice. Earlier 20-world results stay on record as they are.
