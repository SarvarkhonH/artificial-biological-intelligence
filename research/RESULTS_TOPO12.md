# Results: topo12 (seeds 1000-1019)

Protocol: research/PROTOCOL_TOPO12.md (40bc8f1, before the run). Commands: `python -m benchmarks.learned_maps run9
--sigma 0.005 --slip {0|0.1} [--world arena]` (2026-12-30, 20 new worlds, each once per cell). Raw: raw_results/topo12/.

| world, body | topo12 S1 / S2 | topo11 S1 / S2 | topo9 S1 / S2 | dqn S1 / S2 | random S1 / S2 |
|---|---|---|---|---|---|
| maze, steady | 15.15 / 11.05 | 15.15 / 11.05 | 13.1 / 10.9 | 8.65 / 8.1 | 4.6 / 2.2 |
| arena, steady | 16.2 / 14.05 | 16.2 / 14.05 | 12.6 / 11.85 | 9.3 / 6.35 | 3.75 / 2.25 |
| maze, 10% slip | 12.8 / 11.1 | 13.05 / 11.15 | 12.8 / 11.15 | 12.3 / 9.0 | 3.3 / 2.05 |
| arena, 10% slip | 16.05 / 15.9 | 15.65 / 14.8 | 16.05 / 15.9 | 11.25 / 9.55 | 4.2 / 2.0 |

**Registered readings** (paired bootstrap, 95% interval of the mean difference):
1. topo12 is behind neither topo9 nor topo11 in any of the sixteen readings -> **"one creature for both bodies" holds**.
   It behaved exactly as topo11 in all 40 steady lives and as topo9 in the unsteady ones (one maze life differed by
   one food). It is ahead of topo9 in arena steady S1 (+3.6 [1.55, 5.9]); maze steady S1 +2.05 [-0.1, 4.4] not shown.
2. Replication of RESULTS_TOPO11.md: only partly. topo11 ahead of topo9 on S1 with a steady body — repeated in the
   arena (+3.6), not shown in the maze (+2.05 [-0.1, 4.4]). topo11 BEHIND topo9 with an unsteady body — did NOT
   repeat: maze +0.25 [-2.75, 3.15] and 0.0 [-3.5, 3.4]; arena -0.4 [-2.25, 1.25] and -1.1 [-3.4, 0.75]. So the loss
   that motivated topo12 was real on seeds 710-739 and absent here; with 20 worlds I cannot say which is typical.
3. topo12 vs dqn: ahead in maze steady S1 (+6.5 [4.2, 8.8]), arena steady S1 and S2 (+6.9 [4.4, 9.3], +7.7 [6.0, 9.45]),
   arena 10% S1 and S2 (+4.8 [2.4, 7.2], +6.35 [3.2, 9.7]); not shown in maze steady S2 (+2.95 [-0.25, 6.15]) and
   maze 10% (+0.5, +2.1). Ahead of random in all eight.

**What this shows.** topo12 is the safest single version: it is never worse than either parent, because it chooses
between them by a judgement of its own body that was right in every life here. How much it gains over topo9 is
smaller and less certain than RESULTS_TOPO11.md suggested: one clear gain (arena, steady, before the source goes).

**Still weak.** After the source is removed the maze stays hard in both body conditions: S2 about 11 of a ceiling
near 16, 2-4 of 20 lives ending with almost nothing, and no advantage over DQN established there.

**Limits.** Two 15x15 world families; 20 worlds per cell; one sensor-noise level; many hand-given rules. The two
registered runs of topo11 vs topo9 disagree about the unsteady body, which shows the size of world-to-world
variation at n = 20. Energy bill not measured. No claim about general intelligence.
