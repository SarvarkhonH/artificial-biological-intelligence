# Protocol: does local learning add to an innate food-approach prior? (hypothesis H2)
Pre-registered 2026-11-28, BEFORE any code or run for it. Agreed between the maze session and the evolution-track
session. The owner reviews it before anything starts.

## Why
- `RESULTS_MAZE_SIGNAL.md` (C0-C7, tuning seeds 100-109):
  - the plasticity loop learns from the signal it receives: bumps fall on 10/10 seeds whenever the bump dip exists;
  - but food intake equals the frozen twin in all 8 conditions;
  - and the frozen newborn acts close to random (3.34 faints/1k vs 3.2).
- Reading: there is no approach behaviour for reward to shape.
- In animals, innate approach comes from evolution. Evolving it (Baldwin) is too slow to measure before 2027-01-05
  (see `PROTOCOL_EVO_FEASIBILITY.md`). This protocol tests the same idea cheaply: we hand-set the prior.
- The observation is already enough for approach. `baselines/smell_reflex.py` reads only the observation and gets
  2.38 faints/1k vs about 3.2 for random (RESULTS_RUNG1_WORLD A4).

## Relation to rung 1 (stated plainly)
- `PROTOCOL_RUNG1_WORLD.md` forbids birth weights that depend on direction or object type, so this agent is NOT a
  rung-1 agent and cannot meet rung-1 S1/S2.
- Rung 1 keeps its own stop rule unchanged.
- H2 is a new, separate hypothesis: "with an innate visual-taxis prior, the same local learning rule improves
  survival beyond the prior alone".

## Agent (one change from C0's brain)
- Brain:
  - `exd_intero` / `exd_frozen` exactly as in `benchmarks/maze_signal.py` condition C0;
  - code at ab760f8;
  - expansion layer H plus the direct sensory→motor path, D3 config, B and A unchanged.
- **The single change: the prior.** For each ray j (32 rays, centre = 15.5), let the food-type channel be
  `ray_type[j, T_FOOD]`. Every direct synapse from that channel's sensory neurons gets `+w_prior` added to its
  birth weight, then clipped to [0, w_max]. Which motor pool it feeds:
  - j < centre - 1.5 → `turn_left`;
  - j > centre + 1.5 → `turn_right`;
  - otherwise → `forward`.
  This is the same direction rule as `smell_reflex.py` (visual taxis only).
- **Unchanged:**
  - no prior on `eat`, smell, touch, pain or hunger channels;
  - eat timing is left for learning;
  - every other synapse keeps its random draw, with the same random streams as C0.
- **The prior synapses are plastic like all others, and learning is allowed to weaken them.**
  - A keeps each motor neuron's summed plastic input at its birth value, and that birth value includes the prior.
  - So a gain on one synapse is paid for by losses on the others onto the same motor neuron, prior synapses
    included.
  - The end-of-life prior share is reported, so drift away from the prior is visible.
- Arms:
  - `prior_learn`: plasticity on;
  - `prior_frozen`: same wiring and noise, plasticity off.
  Both live in the same world, as in every earlier maze test.

## Step 0: can a taxis-only reflex pay off at all? (no brain; tuning seeds 100-109; added after review by the evolution session)
- **Why this step exists.** The 2.38 of `smell_reflex` comes from taxis PLUS eat-on-reach PLUS nibbling. Eat-on-reach
  ("food on a ray AND that ray is close") is a conjunction. The direct linear path cannot express it, so the prior
  above has no eat part. In the prior brain, eating comes only from motor noise.
- **Two variants** of the existing `SmellReflexAgent`, using only its constructor parameters (no code change), in
  the world and layouts of `maze_signal.py` C0, window on and off:
  - **V1 "taxis only"**: `reach=0` (eat-on-reach off), `drop=1e9` (chemotaxis off), `wall=0` (wall turning off).
    Nibbling (`nibble_p` 0.03) and bump tumbles remain.
  - **V2 "full reflex"**: defaults, as reference.
- **Decision rule, fixed now:**
  - if V1 has fewer faints/1k (window on) than random on >= 7/10 tuning seeds → steps 1-3 run as written;
  - otherwise a working reflex in this world needs eat-on-reach, which a linear prior cannot express. Steps 1-3 are
    NOT run, and that is recorded as the result: "H2 cannot be tested with a linear prior in this brain". The next
    candidate would be an eat prior through the H layer, which would need its own protocol.
- Cost: 40 reflex lives, a few minutes.

### Deviation D1 (2026-11-28, owner-approved, written BEFORE any step-1 code or run)
- **Step 0 is dropped as an invalid proxy.** The reason is in the code, not in the numbers:
  - `smell_reflex._choose` never returns `eat` while food is visible;
  - so V1 could not eat food it saw (0 food in all 20 lives);
  - the prior brain, by contrast, can pick `eat` through motor noise in every state.
- **The gate is now step 1's own registered stop condition**, unchanged. It tests the real prior brain with its
  real motor noise.
- No new parameter. Criteria, seeds, grid and readings are unchanged.
- Two definitions that the text left open are fixed here, before any run:
  - **Prior synapses:** every direct synapse whose sensory neuron reads channel `n_rays + j*N_TYPES + T_FOOD`
    (food type on ray j), going to a motor neuron of the pool given by the rule above. The new weight is
    `clip(birth + w_prior, 0, w_max)`.
  - **Preferred pool for the dominance probe:** the same as `smell_reflex`.
    - Take the nearest visible food ray j (smallest ray distance).
    - The preferred pool is left, right or forward by the rule above.
    - The share is counted over steps where any food is visible.
- Step 1 tuning numbers are run on window on, as registered. Window off is reported only.

## Step 1: choose w_prior (tuning seeds 100-109 only, frozen arm only)
- Grid: w_prior ∈ {0.25, 1, 3, 6} (w_init = 0.1, w_max = 6).
- `prior_frozen`, 10 seeds per value, window on.
- Chosen: the value with the lowest mean faints/1k. Ties go to the smaller value.
- **Learning arms are not run in this step**, so the choice cannot follow a learning result.
- **Stop condition.** If no value has `prior_frozen` below random on >= 7/10 tuning seeds, the prior cannot be
  expressed in this brain. Steps 2-3 are not run, and that is reported as the result.
- Cost: about 40 frozen lives x 175 s / 2 workers, about 1 h.

## Step 2: one sanity life (seeds 100-101, both arms, chosen w_prior)
- Purpose: a crash and probe check only. It is reported and changes nothing.
- No parameter may change after step 1.

## Step 3: evaluation, ONCE, seeds 0-9, both arms
- These are the first and only runs on seeds 0-9 under this protocol.
- Cost: about 10 learning lives x 740 s + 10 frozen lives x 175 s, with 2 workers, about 1.3 h.

## Measurements (seed by seed, both arms, window on)
- faints/1k and per quarter;
- food/1k;
- bumps/1k;
- random-agent faints in the same layout;
- the probes from `maze_signal.py`:
  - L (Q4 - Q1, learn minus frozen);
  - E (P(eat | food in reach));
  - N (steps from food in view to eating it);
- raw dopamine by source;
- action shares;
- weight of the prior synapses at the end, as a share of birth value.
- The smell-reflex baseline is reported on the same seeds, descriptively.
- **Both windows (on and off) are reported.** The criteria use window on, as in every earlier maze test.
- **Prior dominance, logged in steps 1-3:** among steps with food visible, the share where the chosen action is the
  prior's preferred pool (left, forward or right by the rule above).
  - If the chosen w_prior gives a share above 0.90 in `prior_frozen`, a null (b) is read as "no room for learning
    to change actions", not as "learning fails".
- Seeds 0-9 are used here for the first time by an ABI arm. Earlier only the reference arms ran on them (random,
  smell, oracle; RESULTS_RUNG1_WORLD, 2026-11-24). Their layouts do not depend on any hypothesis, so they remain
  valid evaluation seeds.
  - **Note, 2026-11-28 (written before the C0 run on seeds 0-9):**
    - `PROTOCOL_BUMP_CONFIRM.md` runs the C0 brain (no prior) on seeds 0-9 once.
    - No H2 parameter or criterion is chosen from those numbers.
    - H2's prior arms still use seeds 0-9 for the first time in step 3.

## Criteria (fixed now, judged on seeds 0-9 only)
- **(a) The prior works:** `prior_frozen` has fewer faints/1k than random on >= 8/10 seeds, with a negative mean
  difference.
- **(b) Learning adds to the prior (the main result):** `prior_learn` has fewer faints/1k than `prior_frozen` on
  >= 7/10 seeds AND the mean paired difference is < 0.
  - Also reported, secondary: rung-1's stricter rule (>= 8/10 and the paired 95% interval excludes 0).
- **(c) Learning raises intake:** food/1k of `prior_learn` above `prior_frozen` on >= 7/10 seeds.
- Floor fallback, as in `PROTOCOL_MAZE_SIGNAL.md`: if `prior_frozen`'s mean faints < 0.5/1k, (b) is judged on
  food/1k instead.

## Readings (fixed now)
| outcome | reading |
|---|---|
| (a) no | the prior does not work in this brain; H2 untested; no rescue tuning |
| (a) yes, (b) no | learning adds nothing even with a prior. Honest negative: the maze track closes, with the bottleneck in the rule or the motor readout, not in the missing prior |
| (a) yes, (b) yes | first positive learning result in the maze. It also justifies evolving the prior later (Track C) |
| (b) yes, (c) no | learning lowers faints by another route, e.g. hazards. Reported as such; not called "foraging learned" |

## Rules
- At most 2 heavy python processes on the machine, shared with the evolution session.
- No critic, no new mechanism, no `--set`.
- Nothing here changes after the first run. A mistake is written as a dated deviation BEFORE the affected run.
- Code needed (written only after the owner approves):
  - the prior switch in `abi/expand.py` (`prior=0.0` default, bit-identical to C0 when 0);
  - tests:
    - prior 0 equals C0;
    - the prior lands only on food-type → {left, forward, right} direct synapses;
    - the frozen weights stay equal;
  - a runner condition.
