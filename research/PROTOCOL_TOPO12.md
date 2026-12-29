# Protocol: topo12 — use the new behaviours only with a steady body

Written 2026-12-30 before the run. RESULTS_TOPO11.md: topo11's food-seeking and early probing help with a steady
body and hurt with an unsteady one. The creature already learns from its first spins whether its look-arounds
close. **topo12** = topo11 with `steady_only=True`: if it judged its body unsteady, it drops those behaviours (and
is then topo9); otherwise it is topo11. No other change, nothing tuned.

Check of the judgement on 40 dev worlds (900-939), sigma 0.005: judged unsteady in 0/40 mazes and 0/40 arenas with a
steady body; 40/40 and 39/40 at 3% slip; 39/40 and 40/40 at 10% slip. No life scores were looked at for topo12.

**Test.** Two-phase life on **seeds 1000-1019** (a new range, never used), each once per cell of {maze, arena} x
{slip 0, slip 0.10}, sigma 0.005: `python -m benchmarks.learned_maps run9 --sigma 0.005 --slip S [--world arena]`.
Arms: random, dqn, topo9, topo11, topo12.

**Registered readings** per cell on S1 and S2 (paired bootstrap, 95% interval, "ahead"/"behind" only if it excludes 0):
1. topo12 vs topo9 and topo12 vs topo11. The claim "one creature for both bodies" holds only if topo12 is behind
   neither of them in any of the eight readings each.
2. Replication of RESULTS_TOPO11.md on new worlds: topo11 vs topo9 (ahead on S1 steady, behind unsteady?).
3. topo12 vs dqn and vs random.
No constant is changed after the run; no seed is run twice.
