# Protocol: topo11 — why lives fail after the source is removed, and a fix

Written 2026-12-29 before the run. RESULTS_TOPO9.md: in the maze, S2 lives were all-or-nothing.

**Diagnosis (dev seeds 900-919, maze, steady body, sigma 0.005).** Measured inside failing lives:
1. Walks towards visible food failed in loops: 19-21 identical walks from the same spot per life. Causes found by
   step traces: (a) far food is one ray wide and slips between rays after a turn, the creature took that for "gone";
   (b) food seen past a wall corner cannot be walked to, and the same sight restarted the walk at once.
2. The learned regrow time was wrong by a factor of two (631 and 608 steps against about 310): it is the smallest
   gap between two meals at the same place, places split under noise, and once too large it never shrinks because
   the creature only tries when it believes the food is due. It then starved while standing beside regrown food
   (540 steps after a meal, 250 of them standing still).

**topo11** = topo9 with `hunt2=True, probe=True`:
- learns once which way a right turn slides the view, and turns the way that brings food to the middle;
- when thin food slips out of sight it carries on up to four steps towards where it should be;
- gives up a walk that is blocked, and after any unsuccessful walk does not start another for 150 steps;
- learns from how near eating works and tries to eat only within 1.2x that range;
- when getting hungry (energy < 0.5) beside a source it believes is not yet due, it tries anyway — so a wrong
  regrow time corrects itself.
Versions on dev: walk fixes alone (topo10) S1/S2 13.5/8.9 against topo9 12.1/10.1 on 20 mazes — no S2 gain;
probe alone — identical to topo9 (never fired); both together 15.9/12.0. Other cells, 10 dev worlds, topo11 vs topo9:
arena steady 14.7/13.6 vs 13.1/11.3; maze 10% slip 14.7/14.0 vs 13.1/12.5; arena 10% slip 14.4/11.7 vs 16.4/14.7
(worse). Tuned and measured on the same worlds: not a result. Why the probe matters only together with the walk
fixes is not understood.

**Test.** Two-phase life on **seeds 710-719 and 730-739** (never used), each once per cell of {maze, arena} x
{slip 0, slip 0.10}, sigma 0.005: `python -m benchmarks.learned_maps run8 --sigma 0.005 --slip S [--world arena]`.
Arms: random, dqn, topo9, topo11.

**Registered readings** per cell on S1 and S2 (paired bootstrap, 95% interval, "ahead" only if it excludes 0):
topo11 vs topo9; topo11 vs dqn; topo11 vs random. Also the count of lives with S2 <= 3 for topo9 and topo11.
No constant is changed after the run; no seed is run twice. A loss in the unsteady arena is reported as a loss.
