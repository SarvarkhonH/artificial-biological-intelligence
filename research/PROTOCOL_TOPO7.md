# Protocol: topo7 — why some lives ended with no food, and a fix

Written 2026-12-29 before the run. RESULTS_SLIP.md: with an unsteady body 4-7 of 20 lives of topo3 ended at 0-1 food.

**Diagnosis (dev seeds 900-909 only).** Two causes, both in looking around:
1. topo3 learns how many turns make a full round from the FIRST time the view returns. With noisy turns the first
   return is missed and it settles on a multiple (288, 264, 47 seen); it then spins for life (24 986 of 25 000 actions
   were right turns).
2. With 10% turn noise a round often does not close within tolerance; topo3 then starts the look-around again,
   without end (22-24 thousand right turns per life in mazes).

**topo7** = `Topo(L, seed, tour=True, calibrate=12, spin=True, accept="learn")`:
- it first spins 40 turns and takes as the period the smallest number of turns after which views agree best over
  the whole spin (>= 0.98 of the best agreement);
- from the same spin it learns whether its look-arounds close; if they mostly do not (< 0.8), a look-around that
  does not close is retried once and then accepted.
Versions tried on dev seeds: "most rays agree" matching (0.85) — better in the arena, much worse in the maze,
dropped; spin alone; spin + always accept; spin + learned accept; period threshold 0.9 (picked 6 turns in a
symmetric corridor) -> 0.98. Dev means S1/S2, topo7 vs topo3: maze slip 0.1 13.8/11.2 vs 12.1/11.1; arena slip 0.1
15.6/15.2 vs 10.2/9.3; maze slip 0 13.2/9.2 vs 12.9/11.1; arena slip 0 13.9/12.2 vs 14.6/15.8. Tuned and measured
on the same worlds: not a result. With a steady body it may be slightly worse.

**Test.** Two-phase life, fresh **seeds 880-899**, each once per cell of {maze, arena} x {slip 0, slip 0.10}, sensor
noise sigma 0.005: `python -m benchmarks.learned_maps run6 --sigma 0.005 --slip S [--world arena]`.
Arms: random, dqn, topo3, topo7.

**Registered readings** per cell on S1 and S2 (paired bootstrap, 95% interval, "ahead" only if it excludes 0):
1. topo7 vs topo3. 2. topo7 vs dqn. 3. topo7 vs random.
4. Count of lives with S1 <= 1 for topo3 and topo7 (reported; "fixed" only if topo7 has at most 1 of 20 in every cell).
No constant is changed after the run; no seed is run twice.
