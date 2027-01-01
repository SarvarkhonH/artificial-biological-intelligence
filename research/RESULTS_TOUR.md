# Results: a world where one source is not enough (seeds 1300-1339)

Protocol: research/PROTOCOL_TOUR.md (2254e10, before the run). Commands: `python -m benchmarks.learned_maps run12
--sigma 0.005 --regrow 600 [--world arena]` (2027-01-01, 40 new worlds each, every life once; 320 lives). Raw:
raw_results/tour/. topo12 unchanged (code 40bc8f1); neither it nor dqn had been run in this world before.

Eaten food stays away 600 steps: one source gives at most 8.3 meals per 5 000 steps and does not feed the body.
S1 = food in steps 20 000-25 000; favourite site removed; S2 = food in steps 30 000-35 000.

| world | oracle S1 / S2 (privileged) | topo12 S1 / S2 | dqn S1 / S2 | random S1 / S2 | topo12 lives with S1 >= 9 | sites used in S1: oracle / topo12 / dqn | faints in S1 window: topo12 / dqn |
|---|---|---|---|---|---|---|---|
| maze | 20.82 / 13.88 | 6.35 / 4.0 | 2.88 / 1.57 | 2.5 / 1.45 | 17% | 2.62 / 2.15 / 1.52 | 12.4 / 14.8 |
| arena | 24.0 / 18.0 | 8.62 / 5.1 | 7.42 / 4.3 | 2.92 / 2.08 | 35% | 3.0 / 2.65 / 2.5 | 10.3 / 10.2 |

**Registered readings.**
1. topo12 vs random: ahead in all four (maze +3.85 [2.7, 5.03], +2.55 [1.77, 3.3]; arena +5.7 [4.1, 7.45],
   +3.02 [2.02, 4.12]). topo12 vs dqn: ahead in the maze (+3.48 [2.35, 4.62], +2.42 [1.57, 3.3]); NOT shown in the
   arena (+1.2 [-0.53, 2.98], +0.8 [-0.53, 2.1]).
2. Lives above what one source can give (S1 >= 9): 17% in the maze, 35% in the arena — below one half ->
   **"uses more than one source" is NOT met.** By the registered reading: topo12 finds and holds one source; it does
   not tour.
3. Fraction of the oracle: 31% and 29% in the maze (S1, S2), 36% and 28% in the arena.

**What this shows.** When staying beside one source no longer feeds it, the creature starves: it faints 10-12 times
per 5 000 steps (2-3 in the ordinary world) and reaches a third of what the world offers. It does eat from about
two sites per window, so it meets other sources, but it does not travel between them on time. In the arena a plain
DQN does as well. This confirms the caution written in RESULTS_BIG.md and RESULTS_SIXTY.md: the earlier high scores
measured "find one source and return to it reliably", not use of a map to move between goals.

Also new: with ordinary regrowth (300) the oracle's S1 is 38.4 on dev seeds, against topo12's ~15. Every earlier
"ceiling" was the ceiling of a camper, not of the world.

**What stands from before.** Finding and holding a source in two world families, two sizes, with noisy eyes and an
unsteady body, better than DQN — RESULTS_SIXTY.md and RESULTS_BIG.md are unaffected. What falls is any reading of
those results as map-based navigation.

**Limits.** One regrowth time (600), 15x15 worlds only, steady body, 40 worlds each. The oracle reads the world and
is an upper bound, not a fair rival. DQN untuned as before. No claim about general intelligence.
