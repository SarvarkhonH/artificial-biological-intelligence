# Protocol — operant conditioning bench (pre-registered 2026-11-25, before the bench exists)

Decided by the owner after the rung-1 world tuning log (`research/RESULTS_RUNG1_WORLD.md`): eleven learning
configurations, none different from the random agent. Tuning in the world is paused. This bench isolates one
question. It is committed BEFORE the code is written and before any run. Later changes go under "Deviations".

## Question
Can the ABI brain change its own action through reward?
(neural activity -> action -> reward -> synaptic change -> different action)

If the answer is no, we do not go back to the maze; the chain is debugged link by link first.

## The task (instrumental conditioning, Thorndike 1898; reversal learning)
A trial: one of two cues (A or B) is on; the brain chooses one of two actions (LEFT or RIGHT); if the action is
the rewarded one for that cue, food is given immediately after the choice. A wrong choice gives nothing
(no punishment). Trials are separated by a pause.

| phase | trials | cues shown | rewarded |
|---|---|---|---|
| 1 `acq_A` | 300 | A only | A -> LEFT |
| 2 `acq_B` | 300 | B only | B -> RIGHT |
| 3 `both` | 200 | A and B, random order | A -> LEFT, B -> RIGHT (was A kept while B was learned?) |
| 4 `reversal` | 600 | A and B, random order | A -> RIGHT, B -> LEFT |

One life per seed, no reset between phases. Trial counts are fixed now and are not tuned.

## The brain
- Izhikevich neurons and synapses from `abi/net.py`. Two cue populations, two motor pools. Every cue -> motor
  synapse is plastic and learns only by the local dopamine-gated rule in `abi/net.py`. No backpropagation.
- The action is the motor pool with more spikes during the cue; ties are broken at random.
- Innate: cue -> its sensory neurons; noise in the motor pools; the optional lateral inhibition of world
  deviation D1 (same for both pools). Initial cue -> motor weights are i.i.d. from one distribution.
- The third factor may be the reward signal itself or the reward signal minus its own slow running average
  (the baseline that reward-modulated STDP is known to need: Fremaux, Sprekeler & Gerstner 2010). Which one,
  and every other constant, is chosen on tuning seeds only.
- Forbidden: any weight, bias or rule that names a cue-action pair; any use of the phase or trial number
  by the brain.

## Arms
| arm | what it is | what it shows |
|---|---|---|
| `on` | plasticity on; dopamine from interoception: food raises the body's energy, burst = energy gain x hunger | real learning (the ABI hypothesis) |
| `off` | same brain and noise, plasticity off | the natural bias of the circuit |
| `random` | a coin, no brain | chance |
| `external` | plasticity on; a fixed dopamine pulse for every reward, no body | whether the reward signal itself works |

## Seeds
Evaluation: 0-9, run once with the frozen (committed) configuration; every run on them is listed in
`research/RESULTS_OPERANT.md`. Tuning and debugging: 100-109 only.

## Measurement
`correct` of a phase = fraction of rewarded choices in its LAST 50 trials. Also reported: the learning curve in
blocks of 50 trials, final weights per cue-action pair, energy bill (spikes, synaptic events), wall time.

## Success criteria (fixed now)
A seed PASSES for an arm when `correct` >= 0.80 in all four phases.
- **C1 learns:** arm `on` passes on >= 8 of 10 seeds.
- **C2 adapts:** included in C1 (phase 4); reported separately as seeds with `correct` >= 0.80 in `reversal`.
- **C3 learning is the cause:** arm `off` passes on at most 1 of 10 seeds, and so does `random`.
- **C4 reward signal:** arm `external` is reported next to `on`. If `external` passes and `on` does not, the
  fault is in the interoceptive pathway; if neither passes, it is in the learning rule or the action selection.

Outcomes named in advance: C1 and C3 met = "the brain changes its action through reward, including after the
rule is reversed". C1 not met but phases 1-3 reach 0.80 on >= 8 seeds = "learns, but cannot unlearn".
Otherwise = "no instrumental learning demonstrated".

Limit of the claim: a positive result reproduces a textbook effect that reward-modulated STDP models showed in the
2000s-2010s. It is a prerequisite for the maze, not a new finding.

## Deviations
(none)
