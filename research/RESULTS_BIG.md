# Results: a world four times as large (seeds 1200-1239)

Protocol: research/PROTOCOL_BIG.md (c7b4311, before the run). Commands: `python -m benchmarks.learned_maps run11
--sigma 0.005 --world {bigmaze|bigarena}` (2026-12-31, 40 new worlds each, every life once; 320 lives). Raw:
raw_results/big/. topo12 unchanged (code 40bc8f1); it had never been run in a 30x30 world.

S1 = food in steps 20 000-25 000; favourite site removed; S2 = food in steps 30 000-35 000. 30x30 cells, six food
sites, sensor noise 0.005, steady body, same life length as in the small worlds.

| world | topo12 S1 / S2 | map S1 / S2 | dqn S1 / S2 | random S1 / S2 | whole-life food topo12 / map / dqn | lives with S1 <= 3: topo12 / map / dqn |
|---|---|---|---|---|---|---|
| big maze | 14.5 / 11.0 | 7.6 / 6.42 | 5.8 / 3.77 | 1.35 / 1.38 | 77.5 / 46.8 / 25.8 | 5% / 25% / 57% |
| big arena | 15.78 / 16.12 | 2.77 / 3.05 | 2.9 / 2.85 | 2.23 / 1.32 | 97.8 / 21.8 / 18.2 | 0% / 72% / 72% |

**Registered readings** (paired bootstrap, 95% interval of the mean difference):
- topo12 vs random: ahead in all four (+9.6 to +14.8) -> it scales to the larger world as it is.
- topo12 vs dqn: ahead in all four — big maze +8.7 [5.8, 11.4], +7.22 [4.8, 9.53]; big arena +12.88 [11.75, 13.93],
  +13.28 [12.03, 14.38].
- topo12 vs map: ahead in all four — big maze +6.9 [4.7, 9.05], +4.58 [2.35, 6.72]; big arena +13.0 [11.62, 14.25],
  +13.07 [11.28, 14.7].

**What this shows.** The gap widens with the size of the world. topo12 keeps about the level it had in 15x15 worlds
(14.5 and 15.8 against 15.3 and 16.2) while DQN falls to about a third of its small-world level and, in the big
arena, is not distinguishable from random on S1 by eye (2.9 vs 2.2); the hand-written map agent, the reference all
along, falls behind too and in the big arena barely beats random. In the big arena no topo12 life ended a window
with 3 food or less, and removing its favourite source cost it nothing (15.78 -> 16.12), presumably because six
sources leave alternatives near.

**Cautions.**
- The S1 score still has a ceiling near 16-17 for a creature that sits at one source; most topo12 lives are at that
  ceiling, so this is "reliably finds and holds a source in a larger world", not evidence of long-range planning.
- DQN had the same 25 000 steps and the same untuned setting as before; a larger world may simply need a longer
  life or tuning for a gradient learner. This test cannot tell.
- The map agent was written for 15x15 mazes; its fall says its constants do not transfer, not that geometry is useless.
- Big maze: 20% of topo12 lives still end S2 with 3 food or less.

**Limits.** Two world families at two sizes; one body; steady body only at this size; one sensor-noise level; many
hand-given rules in the creature. Energy bill not measured. No claim about general intelligence.
