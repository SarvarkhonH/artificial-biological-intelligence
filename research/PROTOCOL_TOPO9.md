# Protocol: topo9 — learn the look-around period from several spots

Written 2026-12-29 before the run. RESULTS_TOPO7.md left the unsteady maze weak. Two things were tried on dev seeds
(900-939 only):

1. **Tolerant expectations** (an expected view counts as met when 70% or 85% of rays agree, one-ray shift allowed):
   20 dev mazes, 10% slip, S1/S2 means 12.1/8.2 and 10.8/9.7 against topo7's 13.6/11.1 — no gain; dropped.
2. **Direct measurement of the learned period.** In weak lives topo7 had still learned a wrong number of turns per
   round (23, 6). Measured on 40 dev worlds, 10% slip: topo7 learned 12 in 23/40 mazes and 25/40 arenas (the rest 6,
   23, 24, 25, 30). Spinning at 3 / 5 spots a few steps apart and averaging the agreement: 35/40 and 39/40 in mazes,
   33/40 and 38/40 in arenas. With a steady body: 39/40 -> 40/40.

**topo9** = topo7 with `spots=5`: five 40-turn spins, three forward steps between them, before it fixes the period.
Dev (20 mazes, 10% slip), S1/S2: topo9 13.0/13.9, topo7 13.6/11.1 — tuned and measured on the same worlds, not a result.

**Test.** Two-phase life on **seeds 760-779** (registered once in PROTOCOL_TWENTY.md, withdrawn before any run; never
run), each once per cell of {maze, arena} x {slip 0, slip 0.10}, sigma 0.005:
`python -m benchmarks.learned_maps run7 --sigma 0.005 --slip S [--world arena]`. Arms: random, dqn, topo7, topo9.

**Registered readings** per cell:
1. Lives in which the creature took 12 turns for a round: topo7 vs topo9 (count of 20; the truth 12 is known to me,
   not to the creature). "Period fixed" if topo9 has >= 18 of 20 in every cell.
2. S1 and S2 (paired bootstrap, 95% interval): topo9 vs topo7, topo9 vs dqn, topo9 vs random.
No constant is changed after the run; no seed is run twice. The 200 extra spinning steps cost food early in life;
whole-life food is reported too.
