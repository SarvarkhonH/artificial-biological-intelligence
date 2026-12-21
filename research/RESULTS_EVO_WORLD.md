# Results: PROTOCOL_EVO_WORLD.md (af57b0c), code ec4c5ab

`python -m evo.world1 run --seeds 1 2 3`, cloud machine (2 cores), 2026-12-21, 21 min. Raw: `raw_results/evo-world/`.
Each seed once. Food per 600-step life on 512 unseen worlds (total; ceiling ~150 for a creature that knows the site).

| seed | plastic, rule ON | same genome, rule OFF | fixed-evolved | random | P1 | P2 | P3 | P4 |
|---|---|---|---|---|---|---|---|---|
| 1 | 16.6 | 16.6 | 19.1 | 3.3 | no | no | yes | yes |
| 2 | 9.2 | 9.3 | 23.8 | 2.4 | no | no | yes | yes |
| 3 | 27.4 | 27.9 | 25.0 | 3.3 | no | no | no | yes |

**Verdict: FAIL.** P1 0/3, P2 0/3 (P3 2/3, P4 3/3, but with no learning they mean nothing).
- Lifetime learning did not evolve: turning the rule off changes nothing (largest gap 0.5 food).
- Evolution itself was far from done: 9-27 food against a ceiling of ~150, and curves still rising or jumping at
  generation 300. A blind patrol of the four sites would already give roughly 35-40 (estimate, not measured).
  So this run cannot say that learning is impossible here; it says 300 generations of this ES do not reach even
  a good reflex. The test was under-powered, by my choice of budget.
- v0 (smoke) and v1 agree on one thing: evolution took the cheapest route each time and never used the rule.

Not done: longer evolution, other optimisers, a measured patrol baseline. Each needs a new protocol and new seeds.

# Results: PROTOCOL_EVO_WORLD2.md, code 8c9749e (shared competitive world)

`python -m evo.world2 run --seeds 11 12 13`, 2026-12-22, 29 min, each seed once. Food per creature per 400-step life,
4 against 4 in the same arena, 256 unseen worlds. Raw: `raw_results/evo-world/evo_world2_run/`.

| seed | P1: rule ON vs same genome rule OFF | P2: plastic-evolved vs fixed-evolved | evolved vs random genome | P1 | P2 |
|---|---|---|---|---|---|
| 11 | 28.6 vs 33.3 | 30.6 vs 34.7 | 44.0 vs 6.0 | no | no |
| 12 | 29.2 vs 28.7 | 26.5 vs 35.9 | 41.3 vs 7.3 | no | no |
| 13 | 32.0 vs 32.8 | 27.6 vs 37.9 | 49.8 vs 6.4 | no | no |

**Verdict: FAIL.** P1 0/3, P2 0/3.
- Evolution did converge this time (mean food flat near 29-32 from about generation 100) and the creatures beat a
  random genome about 7 to 1. Competition produced capable foragers.
- Lifetime learning was again not used: switching the rule off costs nothing (it helps on seed 11), and creatures
  evolved without the rule beat those evolved with it by 13-37% head to head. The rule was a burden.
- Flaw in my design, seen only after the run: the world supplies about 275 food per life for 8 creatures (~34 each)
  and the evolved populations already eat 29-32. There was almost no food left for a learner to win, so P1/P2 could
  hardly pass whatever the creatures did. This does not rescue the result; it limits what the failure means.

Three evolution attempts (v0 smoke, v1, v2): each produced good reflex foragers and none produced lifetime learning.
