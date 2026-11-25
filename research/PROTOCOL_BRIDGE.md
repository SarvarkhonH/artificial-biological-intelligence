# Protocol — bridge bench: from the operant task toward the maze, one difference at a time
(pre-registered 2026-11-25, before the bench exists and before any run)

## Why
The same rule and constants learn the operant task on 10/10 seeds (`research/RESULTS_OPERANT.md`) and do not
learn the maze (`research/RESULTS_RUNG1_WORLD.md`, about 25 configurations on tuning seeds, none different
from the frozen arm). Constants are no longer changed. The two tasks differ in several ways at once; this bench
adds those differences to the operant task ONE AT A TIME and finds the level at which learning stops.

## Question
Which difference between the operant task and the maze breaks learning: rare reward, reward that needs several
correct actions in a row, a crowded input, or more actions?

## Base task (level 0 of every factor)
The operant circuit and the frozen configuration of `abi/operant.py` at commit `17b847e`, unchanged. Two cues,
shown in random order; rewarded pairs A -> action 0, B -> action 1; reward right after every correct choice.
One life = `learn` 1 000 choices, then `reversal` 1 000 choices (pairs swapped), no reset in between.
`correct` = fraction of correct choices (correct, not rewarded) in the last 100 choices of a phase.

## Factors — each varied alone, everything else at level 0
| factor | what it adds | levels | the maze, for comparison |
|---|---|---|---|
| F1 reward frequency | a correct choice is rewarded only with probability p (a wrong one never) | p = 1, 0.5, 0.2, 0.05 | about 13 meals in 20 000 steps |
| F2 chain | reward only after k correct choices IN A ROW (each to its own random cue); a wrong choice restarts the chain | k = 1, 2, 3, 5 | food needs a sequence of turns, moves and EAT |
| F3 crowded input | n extra input channels (same neurons per channel as a cue) that are on in EVERY trial and carry no information | n = 0, 8, 32, 128 | about 70 of 297 channels active at any step |
| F4 actions | m motor pools instead of 2; the two cues are rewarded for two of them, the rest are never rewarded | m = 2, 5 | 5 actions |

Rules: the brain is never told the factor, the level, the phase or the trial number. Extra channels and extra
pools are wired exactly like the existing ones (initial weights from the same single distribution; inhibition
identical for every pool). No constant of the frozen configuration is changed for any level - if a level
needs retuning to work, that is the finding.

## Arms
- `external`: plasticity on, fixed dopamine pulse per reward (the main arm: no body, so hunger cannot confound).
- `on`: plasticity on, interoceptive dopamine (reported next to it).
- `off`: plasticity off - at every level, to show that extra channels or pools create no bias by themselves.

## Seeds
Code is debugged on seeds 100-109. Because nothing is tuned, the measurement itself is ONE run of every
(factor, level, arm) on seeds 0-9, listed with its commit in `research/RESULTS_BRIDGE.md`.

## Criteria (fixed now)
- A level is LEARNED when `correct` >= 0.80 in `learn` on >= 8 of 10 seeds (arm `external`); with m = 5 actions
  chance is 0.20 and the bar stays 0.80. `reversal` is reported the same way but does not decide.
- Validity: `off` must stay below 0.80 on >= 9 of 10 seeds at every level; level 0 must reproduce the operant
  result (LEARNED). If either fails, the bench is broken and no conclusion is drawn.
- BREAK POINT of a factor = its first level that is not LEARNED.

## How the result will be read (written before seeing it)
- A factor that breaks at a level milder than the maze's own value is a sufficient cause of the maze failure.
  Several factors may be.
- A factor that is still LEARNED at its hardest level is not, by itself, the cause.
- If no factor breaks alone, the cause is in their combination: the next step is pairs of factors (a new
  protocol), not new constants.
- Whatever the outcome, this bench says where learning stops. It does not say how to fix it, and a fix is not
  part of this protocol.

Limits: the bench is still far simpler than the maze (cues are separate populations, no space, no body in the
main arm). A break point here is evidence about the cause, not proof.

## Deviations

### A1 — 2026-11-25: amendment requested by the owner, before any measurement
State when written: a first version of the bench code existed (uncommitted) and had been started once on debug
seed 100 only; that run was stopped before it finished and nothing from it was read. No run on seeds 0-9.
Everything above stays in force except what this amendment replaces.

1. **F2 is split in two**, so that "fewer rewards" and "later reward" are not mixed:
   - **F2a delayed reward** (temporal credit). The dopamine for a correct choice is released not in its own
     pause but in the pause of the j-th following trial, with the other choices made in between. Reward
     probability and number of rewards are unchanged. Levels j = 0, 1, 2, 5 trials (one trial = 50 ms cue +
     300 ms pause, so about 0, 0.35, 0.7, 1.75 s; the eligibility trace is 200 ms).
   - **F2b chain** as registered: reward only after k = 1, 2, 3, 5 correct choices in a row; a wrong choice
     restarts the chain.
2. **F1 bookkeeping.** For every life and phase the record holds: trials, correct choices, rewards actually
   given, accuracy, and trials to criterion. Expected rewards = p x correct choices (at p = 0.05 a brain at
   chance in `learn`, about 500 correct, gets about 25); the reported number is always the real count.
3. **F3 defined precisely.**
   - All F3 levels have the SAME neurons and synapses: 2 cue channels + 128 extra channels are always built;
     at level n, n of the 128 are noise channels and the rest stay silent (no input, so they never fire).
     Level F3 n = 0 (all 128 silent) is run as its own reference.
   - Which extra channels are noise is drawn per seed.
   - A noise channel is on in a trial with probability 0.5, independently per channel and per trial,
     independent of the cue, the choice and the reward. Cue channels are unchanged. Noise is present in
     `learn` and in `reversal`.
4. **F4 defined precisely.** m = 5 pools; cue A -> pool 0 and cue B -> pool 1 in `learn`, swapped in
   `reversal`; pools 2-4 are never rewarded in either phase. Chance accuracy = 0.20 (0.50 for m = 2).
   The 0.80 bar is the same.
5. **Reported for every life:** learning curve (accuracy in blocks of 50 trials), final accuracy (last 50
   trials) in addition to the deciding `correct` (last 100), trials to criterion (first 50-block >= 0.80),
   and whether the criterion still holds at the end. The deciding criterion (>= 0.80 on >= 8 of 10 seeds)
   is unchanged.

Conditions after A1 (arms `external`, `on`, `off` each; seeds 0-9, one run):
`base`, F1 p = 0.5 / 0.2 / 0.05, F2a j = 1 / 2 / 5, F2b k = 2 / 3 / 5, F3 n = 0 / 8 / 32 / 128, F4 m = 5.
