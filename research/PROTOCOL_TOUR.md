# Protocol: a world where sitting at one source is not enough

Written 2027-01-01 before the run. In every test so far a creature that finds one source and stays scores about 16
per 5 000 steps (regrowth 300), and most topo12 lives sit at that value. The privileged oracle
(benchmarks/oracle.py, reads the world) shows what touring all sources is worth in the same small maze with regrowth
300: S1 mean 38.4 on dev seeds 900-919 — so topo12's ~15 was a third of what the world offers. That ceiling hid
whether the creature's map is used for anything beyond returning to one place.

**World.** The 15x15 maze and arena as before, but eaten food stays away 600 steps (`--regrow 600`). One source then
yields at most 8.3 meals per 5 000 steps and does not cover the body's needs; two sources 16.7; three 25.
Environment check (CLAUDE.md rule 5) on dev seeds 900-919, S1/S2 means: oracle 20.2/13.6 in the maze and 23.6/17.6 in
the arena (solvable); hand-written map agent 2.8/2.1 and 2.6/1.1 (random level: it assumes regrowth 300, so it is
left out); random about 2. topo12 and dqn were NOT run in this world on any seed.

**Test.** Two-phase life (S1 = food in steps 20 000-25 000; favourite site removed; S2 = steps 30 000-35 000), sensor
noise 0.005, steady body, **seeds 1300-1339** (new, never used), each once per world:
`python -m benchmarks.learned_maps run12 --sigma 0.005 --regrow 600 [--world arena]`.
Arms: random, oracle (privileged reference, not a competitor), dqn, topo12 (unchanged, code 40bc8f1).

**Registered readings** per world:
1. topo12 vs random and vs dqn on S1 and S2 (paired bootstrap, 95% interval).
2. Share of topo12 lives with S1 >= 9 (more than one source can give) and the mean number of distinct sites it ate
   from in the S1 window. "Uses more than one source" if that share is at least one half.
3. topo12's S1 and S2 as a fraction of the oracle's.
If topo12 fails, the reading is "finds and holds one source; does not tour" and it is not tuned on these seeds.
No constant is changed after the run; no seed is run twice.
