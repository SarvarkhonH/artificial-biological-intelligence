# Protocol — Rung 1 in the world (pre-registered 2026-11-24, before any ABI agent result exists)

Frozen baseline: git tag `baseline-2026-11-24` (substrate + Pavlov circuit, 102 tests passing, brain not connected
to the world). This file is committed BEFORE the first ABI agent is run. Any later change goes in the
"Deviations" section at the bottom, with date and reason. Nothing above that section is edited after the commit.

## Question
Can an ABI brain learn, from its own experience in the 2D world, to find food and survive?

Nothing else is in scope: no 3D world, no chip, no new architecture, no monetisation.

## What counts as an ABI brain here
- Izhikevich neurons and synapses from `abi/net.py`; learning only by its local rules (STDP, dopamine-gated
  three-factor). No backpropagation, no surrogate gradients, no evolutionary search over weights.
- The agent receives ONLY the observation vector (`act(obs) -> int`, harness rule D01). It never calls `bind`,
  never reads the World, coordinates, the layout or `info`.
- Reward is never given by the world. Dopamine is computed inside the agent from two interoceptive entries of the
  observation: `energy` and `pain`.

### Declared innate structure (everything else must be learned)
1. Sensory encoding: which observation entry drives which sensory neuron (the "eyes, nose, skin"). Fixed.
2. Five motor pools, one per action; the action of a step is the pool with the most spikes in that step's
   time window (ties: random among the tied). No other decoding.
3. Interoception → dopamine pathway (hunger, pain).
4. Background noise that makes the newborn act at random.

### Forbidden (this is what "hand-coded reflex" means)
- Initial sensory→motor weights that depend on ray direction, object type or sense. They must be i.i.d. draws
  from ONE distribution for every sensory→motor synapse.
- Any rule of the form "if food is seen on the left, turn left", any use of position, heading or step count.
- Any per-layout or per-seed setting.
Check: a unit test asserts the initial sensory→motor weight statistics are identical across ray directions and
object types, and arm A3 (below) must behave like the random agent. If the frozen newborn is clearly better than
random, the wiring contains a reflex and the result is void.

## The test (unchanged repository code)
Benchmark #1 `survival` in `benchmarks/scenarios.py`, full mode: window 1 = 20 000 steps in a novel default
world (15x15 braided maze, 3 food, 3 hazards, regrowth 300) with smell ON; window 2 = 20 000 steps in a SECOND
novel layout with smell OFF, same life, no reset of the agent. World, senses and physics at their defaults.
Agent and world seeds derived exactly as in `benchmarks/run.py::_job`.

## Arms
| arm | what it is | why |
|---|---|---|
| A1 `abi_intero` | ABI agent, plasticity on; dopamine burst = energy gain x hunger (1 - energy before eating); dopamine dip = pain | the hypothesis |
| A2 `abi_external` | identical, but a fixed-size dopamine burst for every eating event and a fixed dip for every pain event, independent of hunger | does interoceptive scaling matter |
| A3 `abi_frozen` | identical wiring and noise, plasticity OFF | is learning the cause; also the reflex check |
| A4 `smell` | hand-coded smell reflex (repository baseline) | what no learning but good hand-wiring gives |
| A5 `random` | random agent | floor |
| A6 `oracle` | omniscient oracle | ceiling |

## Seeds
- Evaluation: the 10 public dev seeds 0–9 (`benchmarks/seeds.py`). Every run of an ABI arm on these seeds is
  listed in `research/RESULTS_RUNG1_WORLD.md` with its git commit — no unreported reruns, no dropped seeds.
- Tuning and debugging of the ABI agent: seeds 100–109 only. The agent's configuration is frozen (committed) before
  its first run on seeds 0–9.
- Hidden seeds (`benchmarks/.hidden_seeds.json`) are not read; they are for a final confirmation by the owner.

## Measurements
Primary: `faints_per_1k_on` (window 1; lower is better).
Secondary: `food_per_1k_on`; `faints_per_1k_off`; faints per 1 000 steps in each quarter (5 000 steps) of each
window; energy bill per world step (spikes, synaptic events); wall-clock time.
Quarter rates are obtained by a runner that lives the same life in 5 000-step chunks and reads `world.stats`
between chunks; it must reproduce the repository's `survival` numbers for A4/A5 exactly, or it is not used.

## Success criteria (fixed now)
Paired by seed, n = 10. "Better on k/10" counts seeds; the paired mean difference is reported with a 95% t-interval.
- **S1 learning exists:** A1 `faints_per_1k_on` lower than A3 on >= 8/10 seeds AND the paired interval excludes 0.
- **S2 beats the reflex:** A1 lower than A4 on >= 8/10 seeds AND the paired interval excludes 0.
- **S3 improves within the life:** in window 1, A1's last-quarter faint rate is lower than its first-quarter rate
  on >= 8/10 seeds, and A3 shows no such improvement (rules out the world getting easier).
- **S4 carries over to a new situation:** A1's first-quarter faint rate in window 2 (new layout, smell off) is
  lower than that of a NEWBORN A1 placed directly into the same window-2 layout with smell off, on >= 8/10 seeds.
- Reported but not expected: the repository pass rule (faints <= 0.10 x random on the same layout).

Outcomes are named in advance: S1 and S2 both met = "learns to survive better than the reflex"; S1 only =
"learns, but not better than a hand-written reflex"; S1 not met = "no learning demonstrated". A1 vs A2 is
reported descriptively; a devaluation test of the interoceptive hypothesis is a later stage, not part of this one.

## Stop rule
The six weeks are for testing the hypothesis, not for keeping the project alive. If by 2027-01-05 no frozen ABI
configuration meets S1 and S2 on seeds 0–9, the hypothesis "one ABI brain with only local rules and interoceptive
dopamine learns to survive in this world" is recorded as NOT supported in its present form, and the negative result
is published in the repository with all runs.

## Deviations

### D1 — 2026-11-25: symmetric lateral inhibition between the motor pools (approved by the owner)
**What changes.** A fifth item is added to the declared innate structure: every motor pool excites its own small
group of fast-spiking interneurons, and those interneurons inhibit the motor neurons of the four OTHER pools.
These synapses are fixed (never plastic), all-to-all, and have the same sizes and weights for every pool, so no
action is favoured. Sensory input does not reach the interneurons. Nothing else in the protocol changes: the
test, arms, seeds, measurements, success criteria and stop rule stay as written above.

**Why.** Tuning log in `research/RESULTS_RUNG1_WORLD.md` (commit f36302a): seven configurations on tuning seeds
100 and 101, none different from the random agent. In all of them the five pools fire together in every step
(17-18 motor spikes per step, action counts uniform), so the eligibility trace does not single out the action
that was taken and dopamine cannot credit it.

**What was known when this was decided.** Only tuning seeds 100 and 101. No ABI arm had been run on evaluation
seeds 0-9. The seven earlier rows of the tuning log are kept as they are.

**Conditions.**
1. The strength of the inhibition is chosen on seeds 100-109 only.
2. Arm A3 (frozen) has the same inhibition, and must still behave like the random agent (reflex check unchanged).
   A unit test asserts the inhibitory wiring is identical for all five pools.
3. A new arm A1n `abi_intero` with the inhibition switched off and every other setting identical is run next to
   A1, on tuning seeds and later on seeds 0-9, so the effect of the mechanism itself is measured.
4. Limit of the claim: if A1 learns with inhibition, that shows a control mechanism the learning rule needs
   (competition between actions). It is not a new learning mechanism.

### D2 — 2026-11-25: reward baseline and pre-before-post eligibility (approved by the owner)
**What changes.**
1. Reward baseline. The dopamine that reaches the synapses is the interoceptive signal of declared item 3
   (burst for energy gain x hunger, dip for pain) MINUS its own slow running average over world steps
   (`baseline_tau`, one leaky integrator inside the agent). It still uses only `energy` and `pain`.
2. Eligibility from pre-before-post pairs only (`a_minus = 0`). This is a value of an existing constant of the
   local rule, recorded here because it departs from the Izhikevich (2007) window used so far.
Nothing else changes: test, arms, seeds, measurements, success criteria, stop rule and all other constants.

**Why.** The operant bench (`research/RESULTS_OPERANT.md`, commits 8acc2ce, 17b847e, 12a7e97) passed its
pre-registered criteria on seeds 0-9 (learning on 10/10, plasticity off 0/10) and its tuning log isolated two
causes: without the baseline every weight saturates and choice stays at chance (the end state seen in the maze),
and with the LTD-dominant window the bench learns the wrong way round (0.00-0.10 correct).

**Expected effect (written before any maze run with these changes).** Weights should no longer all sit at
w_max or at 0, and action counts should stop being uniform. Whether faints fall below the frozen arm is the
open question; the maze still has 297 input channels, 5 actions and about 12 meals per 20 000 steps, so no
improvement is a likely outcome.

**How it is tested (tuning seeds 100-109 only; evaluation seeds 0-9 are not touched).** A 2 x 2 ablation of
`abi_intero` with every other constant at the committed defaults: neither change, baseline only,
`a_minus = 0` only, both; plus `abi_frozen` on the same seeds. `baseline_tau` is set to 500 steps in advance
and is not tuned in this ablation. Compared pairwise by seed.
