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
