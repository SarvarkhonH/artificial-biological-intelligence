# Results: topo9 (seeds 760-779)

Protocol: research/PROTOCOL_TOPO9.md (37f111c, before the run). Commands: `python -m benchmarks.learned_maps run7
--sigma 0.005 --slip {0|0.1} [--world arena]` (2026-12-29, 20 fresh worlds, each once per cell). Raw: raw_results/topo9/.
(The session's worker restarted during the run; the run itself continued and all 320 lives finished once.)

| world, body | lives with period 12: topo7 / topo9 | topo9 S1 / S2 | topo7 S1 / S2 | dqn S1 / S2 | random S1 / S2 | whole-life food topo7 / topo9 |
|---|---|---|---|---|---|---|
| maze, 10% slip | 14 / 20 | 15.0 / 10.9 | 12.2 / 9.35 | 10.25 / 9.8 | 3.7 / 2.6 | 68.0 / 79.5 |
| arena, 10% slip | 15 / 20 | 16.0 / 15.0 | 15.85 / 15.5 | 15.2 / 9.75 | 3.8 / 3.15 | 94.7 / 104.7 |
| maze, steady | 20 / 20 | 13.85 / 10.3 | 13.7 / 9.15 | 9.55 / 7.4 | 3.1 / 2.05 | 80.7 / 81.4 |
| arena, steady | 20 / 20 | 15.6 / 14.55 | 14.75 / 14.1 | 10.9 / 7.55 | 4.7 / 2.75 | 95.0 / 95.6 |

**Registered readings.**
1. Period: topo9 took 12 turns for a round in 20 of 20 lives in every cell -> "period fixed" by the registered rule
   (topo7: 14 and 15 of 20 with the unsteady body; its misses were 6, 23, 24, 25).
2. topo9 vs topo7 (paired bootstrap, 95%): ahead in maze 10% S1 (+2.8 [0.25, 5.35]); not shown in the other seven
   (all intervals include 0; means from -0.5 to +1.55).
   topo9 vs dqn: ahead in five of eight (maze 10% S1 +4.75 [1.8, 7.85]; arena 10% S2 +5.25 [2.5, 7.85]; maze steady
   S1 +4.3 [2.0, 6.7]; arena steady S1 +4.7 [2.05, 7.4], S2 +7.0 [4.7, 9.3]); not shown in maze 10% S2 (+1.1
   [-1.8, 4.0]), arena 10% S1 (+0.8 [-3.0, 4.4]), maze steady S2 (+2.9 [-0.7, 6.45]).
   topo9 vs random: ahead in all eight.

**What this shows.** The direct measurement held on fresh worlds: spinning at five spots makes the creature learn
the true look-around period every time, and in the weakest cell so far (maze, unsteady body) it is now ahead of DQN
before the source is removed (15.0 vs 10.25) and ahead of topo7. The 200 extra spinning steps did not cost food
over the life. Elsewhere topo9 and topo7 are not separable.

**Still weak.** After the favourite source is removed, maze lives remain all-or-nothing in both body conditions
(S2 values from 0 to 20; mean about 10.5 against 15 in the arena), and there topo9 is not separable from DQN.
In the arena with an unsteady body DQN catches up on S1 (15.2 vs 16.0).

**Limits.** Two 15x15 world families, 20 worlds per cell, one sensor-noise level, unbiased independent motor noise.
Hand-given: 40-turn spins at five spots three steps apart, thresholds 0.98 and 0.8, look-around, tolerance rule,
hunger threshold, walking to the learned food signal. Energy bill not measured. No claim about general intelligence.
