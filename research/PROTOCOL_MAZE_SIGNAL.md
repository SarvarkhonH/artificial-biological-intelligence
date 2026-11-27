# Protocol — why the maze agent does not learn: reward sparsity, punishment imbalance or delayed credit?
(pre-registered 2026-11-27, BEFORE any code for it and before any run. Owner reviews this file before anything starts.)

## Starting point (measured, `RESULTS_EXPAND_DIRECT.md` step 3, run `20261127-170904-exd-step3`, code 3759638)
`exd_intero` (expansion H + direct sensory -> motor, one B+A) beat `exd_frozen` on 4/10 tuning seeds (need >= 7),
mean paired difference -0.04 faints / 1k. No fall of faints over quarters. Measured per 1000 steps (window on):
food 0.30-0.70, bumps 105-143. Plasticity made motor drive larger and choices less decisive, and `forward` rarer.

Correction to that file, found while writing this protocol: the "almost equal +/- dopamine" numbers (`da_pos`,
`da_neg`) are taken AFTER the reward baseline (D3: `baseline_tau` 500 steps) is subtracted, so they are close to
equal by construction and say nothing about the raw balance. The RAW signal, estimated from the world constants
(`abi/agent.py` `_dopamine`, `world/config.py`): one bump = pain 0.1 -> dip -0.05; one meal = +1.0 x 0.35 x hunger
(<= 0.35). Per 1000 steps that is about -5 to -7 from bumps against about +0.05 to +0.2 from food, i.e. punishment
outweighs reward by roughly 30-100x. This is an estimate, not a measurement; the runs below measure it.

## Three candidate causes (each can be true alone; none is assumed)
- **P — punishment imbalance.** The learning signal is almost all bump dips; they teach "move less / avoid
  forward" and drown the rare food bursts.
- **S — reward sparsity.** Food bursts are too rare (~6-14 per 20 000-step window) for the rule to accumulate any
  stimulus -> action association before noise and normalisation (A) wash it out.
- **D — delayed credit.** The actions that lead to a meal happen many steps before the burst; the eligibility trace
  (tau_c 200 ms = 10 world steps of 20 ms) has decayed by then. Only the last few actions (mostly `eat`) are credited.

## Agent, world, runner — fixed for every condition
- Agent arms `exd_intero` (learning) and `exd_frozen` (same wiring, same noise streams, plasticity off), code as at
  3759638 plus ONLY the condition switches listed below. No other change to the agent, no critic, no new mechanism.
- Runner `benchmarks/rung1.py` life: same worlds, layouts, seeds, order of random draws, 20 000 steps per window,
  window "on" (smell) then window "off". Learning and frozen arms in every condition run in the SAME world.
- Every switch is a named, frozen condition in code (no `--set`); the condition is recorded in each result.

## Conditions — exactly one factor differs from C0
| id | name | the single change | factor isolated |
|---|---|---|---|
| C0 | original | none (must reproduce run 20261127-170904 bit for bit) | baseline |
| C1 | no bump pain (world) | `Physics.bump_pain` 0.1 -> 0 (no pain sensation AND no dip from bumps; touch input unchanged) | P, but also removes a sensory input |
| C2 | bump dip off (agent) | world unchanged; the agent's dopamine ignores a pain value <= 0.1 (a pure bump; hazards are >= 1.0 and faints 1.0 still dip). Pain is still SENSED | P, signal only |
| C3 | frequent food | `WorldConfig.n_food` 3 -> 12. The first 3 food cells, the walls and the hazard cells must be identical to C0 (the 9 extra food cells are drawn from floor cells left after the hazards; test) | S |
| C4 | reward only | world unchanged; `da_pain` 0.5 -> 0 (no dips at all; bursts unchanged) | P (all punishment) |
| C5 | punishment only | world unchanged; `da_food` 1.0 -> 0 (no bursts; dips unchanged) | control for C4: is anything learned from food at all? |
| C6 | long trace | world unchanged; `tau_c` 200 -> 2000 ms (10 -> 100 world steps) | D |
| C7 | long trace + frequent food | C3 and C6 together - the ONLY two-factor condition, run only if C3 and C6 are both run; read as an interaction, never as evidence for one factor | D x S |

C1 and C2 are both kept on purpose: if C1 helps and C2 does not, the effect came from the sensory change, not from
the punishment signal.

## Seeds
- All conditions on tuning seeds 100-109 (comparable with C0 and with D3/D4/step 3; these seeds were used for
  tuning, so no result here is called an evaluation).
- Evaluation seeds 0-9 are NOT run under this protocol. If a cause is identified and later a fix is built, that fix
  gets its own protocol and one evaluation run on 0-9.
- `--workers 2` at most. Estimated cost: ~740 s per learning life, ~175 s per frozen life -> ~1.3 h per condition,
  ~10 h for C0-C7.

## What is measured (every life, every seed, both arms, both windows; reported seed by seed)
1. Survival: faints / 1k steps; also faints in each quarter of the window.
2. Food / 1k steps (= reward events / 1k) and eat misses / 1k (`eat` with no food in reach).
3. Wall collisions: bumps / 1k, and bumps per `forward` action.
4. Dopamine balance, RAW (before the baseline) and AFTER the baseline, each split by source: food bursts, bump
   dips, hazard dips, faint dips (sum and count per 1k steps).
5. Action shares; motor spikes / step; winner share; direct share of the input sum; top-5 input share.
6. **Learning curve (separate metric L):** L = (faints Q4 - faints Q1)_learning - (faints Q4 - faints Q1)_frozen,
   window on. L < 0 means the learning arm improved more within its life than its frozen twin.
7. **Immediate-credit probe (separate metric E):** P(`eat` | food within eat_radius), learning minus frozen,
   last quarter of window on. Read by the harness from the world after each step, never by the agent. `eat` is
   rewarded in the SAME step, so E tests learning with no delay at all.
8. **Navigation probe (separate metric N):** mean steps from a food item coming into view to eating it, learning
   minus frozen, last quarter of window on (food in view = a vision ray of type food).

## Criteria (fixed now, same for every condition)
- A condition "**learns**" when BOTH hold: `exd_intero` has fewer faints / 1k (window on) than `exd_frozen` on
  >= 7/10 seeds AND the mean paired difference is negative. (Same rule as every earlier maze test.)
  Fixed fallback, only for floor effects: if `exd_frozen`'s mean faints in that condition is < 0.5 / 1k, the rule
  is applied to food / 1k (more is better) instead. Which metric applies is decided by the frozen arm alone.
- "**Improves within life**": L < 0 on >= 7/10 seeds.
- "**Learns the immediate contingency**": E > 0 on >= 7/10 seeds.
- "**Better than C0**" for a condition X: (learning - frozen) faints difference smaller in X than in C0 on
  >= 7/10 seeds (paired by seed).

## Predictions and refutation conditions (written before any run)
| cause | predicts | refuted if |
|---|---|---|
| P | C2 and C4 learn or are better than C0; C5 is not; C1 behaves like C2 | C2 and C4 both NOT better than C0 |
| P via sensing (not signal) | C1 better than C0, C2 not | C1 not better than C0 |
| S | C3 better than C0, and E rises in C3 | C3 not better than C0 |
| D | E > 0 already in C0 (the immediate act is learned) while N is not better than frozen; C6 better than C0 | E not > 0 in C0, or C6 not better than C0 |
| none of these | no condition better than C0 | — (then the bottleneck is elsewhere: representation, motor noise, or the rule itself) |

How combinations are read (fixed now):
- Removing bump dips helping (C2/C4) does NOT by itself show a credit problem: it shows punishment imbalance. D is
  supported only by the D row (E > 0 in C0 with N not better, and C6 better than C0).
- If C3 helps but C6 does not: reward rate, not trace length, is limiting (S over D).
- If C6 helps only together with C3 (C7 learns, C6 and C3 alone do not): D and S interact; neither alone is shown.
- If C5 learns as well as C0 or better: the food signal contributes nothing in C0; the agent's behaviour is
  set by pain alone.
- A condition that learns here is NOT a fix: it changes the world or removes part of the signal. It only names the
  cause. The fix must work in the original world (C0) and is a separate protocol.

## Order and stopping
1. Code for the switches + probes + tests; C0 must reproduce run 20261127-170904 exactly (test against its
   results.json). Commit before any condition runs.
2. C0, then C2, C4, C5, C3, C6 (each 10 seeds x 2 arms), then C1, then C7 only if C3 and C6 were both run.
3. No early stopping on a good result. A condition is stopped only if it crashes; a crash is rerun unchanged.
4. Nothing in this file is changed after the first run. A mistake found later is written as a dated deviation
   below, before the affected run, never after seeing it.

## Deviation D1 (2026-11-27 20:55, after C0, before any valid C2 run)
Bug found in the C2 switch: the agent reads pain from the float32 observation, where a bump is 0.10000000149,
and the gate compared it with `bump_pain + 1e-9` = 0.100000001, so it NEVER fired; the first two C2 lives
(`results/maze_signal/20261127-202907-C2`, seeds 100-101) were therefore identical to C0. Seen because the C2
numbers matched C0 exactly. That run is INVALID and is not used. Fix: tolerance 1e-6 (a bump is 0.1, the next
pain value is >= 1.0, so the rule is unchanged in meaning); new tests read the gate with a float32 value and check
in a real C2 life that no bump dip is delivered. C0 is unaffected (the gate is off there; C0 reproduced step 3
with 0 mismatches) and is kept. C2 and the rest are run from the start, in the registered order. Nothing else
changes.
