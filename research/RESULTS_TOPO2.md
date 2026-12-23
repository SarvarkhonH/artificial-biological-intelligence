# Results: topo2 (seeds 800-819)

Protocol: research/PROTOCOL_TOPO2.md (c93efe9, before the run; 1806e73 is a behaviour-neutral edit made before the run
to satisfy tests/test_topo.py). Command: `python -m benchmarks.learned_maps run2` (2026-12-24, 20 fresh mazes, each
once). Raw: raw_results/topo2/. S1 = food in steps 20 000-25 000; then the favourite site is removed; S2 = food in
steps 30 000-35 000.

| arm | S1 | S2 | faints S1 | faints S2 | whole-life food |
|---|---|---|---|---|---|
| topo2 | 14.9 | 11.1 | 2.05 | 7.15 | 85.2 |
| map (hand-written geometry) | 14.15 | 13.1 | 4.55 | 5.55 | 89.15 |
| topo | 12.4 | 7.4 | 4.5 | 10.85 | 66.3 |
| dqn | 11.1 | 6.5 | 5.5 | 11.0 | 53.3 |
| random | 2.95 | 2.8 | 17.3 | 17.15 | 19.75 |

**Registered readings** (paired bootstrap, 95% interval of the mean difference):
1. topo2 vs topo: S2 +3.7 [-0.05, 7.4] — **not shown** (the interval reaches 0); S1 +2.5 [-0.35, 5.7] — not worse, not shown better.
2. topo2 vs dqn: S1 +3.8 [1.0, 6.35] **ahead**; S2 +4.6 [1.0, 8.05] **ahead**.
3. topo2 vs map: S1 +0.75 [-2.0, 3.15], S2 -2.0 [-6.35, 2.2] — not separable either way.
Also: topo vs dqn S1 +1.3 [-2.15, 4.55] — the S1 lead of the old topo over dqn seen on seeds 780-799 did NOT repeat
here; topo vs map S2 -5.7 [-9.65, -1.55] behind, as before.

**What this shows.** A creature with no maze geometry written in, no weights and no backprop is ahead of DQN both
before and after its food source is taken away, and cannot be told apart from the hand-written map agent on these
20 mazes. The improvement over the old topo is in the expected direction on both scores but is not established by
the registered rule. topo2 still fails outright on some mazes (S2 of 0-6 on 7 of 20; S1 of 0 on one).

**Limits.** One maze family; 20 mazes; exact view matching in a noise-free deterministic world (untested with noise);
hand-given habits (look-around, walk towards the learned food signal, hunger threshold, back-off rule); developed over
five versions on dev seeds 900-909; "not separable from map" is absence of evidence with n = 20, not equality.
Energy bill not measured. Nothing here is a claim about general intelligence.
