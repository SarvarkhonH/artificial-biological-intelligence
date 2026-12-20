# Protocol: dopamine as a learned TD prediction error (reopening the maze track)

Written 2026-12-19, **before any code or run for it**. Approved by the owner in chat ("ha qil") as the reopening
required by `ARCHIVE_MAZE.md`. Branch `reopen/td-critic`, from `archive/open-record` (3f935de).

## Why this is a new question, not another parameter change
Every maze configuration so far (D1-D4, expansion, C0-C7) fed the actor the **raw** interoceptive signal (food burst,
pain dip, minus a running mean). None used a learned **prediction** of that signal. The bridge bench showed delay as
one of the two large breaks, and the only mechanism that fixed delay there (the critic, `RESULTS_CRITIC.md`) was
never run in the maze. In biology, phasic dopamine reports a temporal-difference prediction error (Schultz, Dayan &
Montague 1997), not the raw reward. A second gap: the learnability check compared ABI's 20 000-step lives with
learners that got the `fainted` flag in their learning target and, for the linear learner, needed 500 000 steps.

## Questions, in order (each step runs only if the one before it allows)
- **Q1 (biology first).** Does the TD critic reproduce the Schultz result: after conditioning, the dopamine
  response moves from the reward to the cue, and omitting the reward makes it dip below baseline at reward time?
- **Q2 (fair instrument).** Can a linear Sarsa(lambda) learner learn the C0 maze with ABI's reward and **no
  `fainted` flag anywhere**, at 20 000, 100 000 or 500 000 steps?
- **Q3 (the brain).** Does ABI (expansion + direct, B+A; arm `exd_intero`) learn the maze when its dopamine is the
  critic's TD error instead of the raw signal?

## The critic (fixed in advance; nothing tuned)
Rate level, linear, TD(lambda) (Sutton 1988), the learning rule a three-factor rule: presynaptic trace x global error.
- Features phi(s) = the observation recoded exactly as ABI and LIN recode it (`baselines.standard_learners.encode`:
  closeness, hunger), plus a constant 1. Value V(s) = v . phi(s), v starts at 0.
- Each world step t, after the observation: r_t = ABI's raw interoceptive signal (`learnability.Reward("abi")`, from
  energy and pain only); delta_t = r_t + gamma V(s_t) - V(s_{t-1}); e = gamma lambda e + phi(s_{t-1});
  v += alpha / |phi(s_{t-1})|^2 x delta_t x e. On the first step delta = 0.
- gamma = 0.99, lambda = 0.9, alpha = 0.03: the values LIN already uses (`GAMMA`, `lam`, its S20 alpha), so no new
  constant is chosen. There is no episode end: the trace is never reset.
- In Q3 the dopamine pulse given to the brain is delta_t in place of the raw signal. Everything after it (the
  brain's own running baseline, B+A, noise, wiring) is `exd_intero` unchanged.
- Limit, stated now: the critic is not made of spiking neurons (as in `abi/critic.py`).

## Signals each agent gets (policy input / reward / learning target)
| agent | policy input | reward | learning target uses |
|---|---|---|---|
| LIN, flag (reference, = the old test) | observation | R-abi | `fainted` (cuts bootstrap, resets trace) |
| **LIN, no flag** | observation | R-abi | nothing else: never `done` |
| ABI `exd_intero` | observation | raw R-abi as dopamine | nothing else |
| **ABI `td_intero`** | observation | delta of the critic as dopamine | critic: observation and R-abi only |
| ABI `exd_frozen` | observation | none (plasticity off) | - |
| random | none | none | - |
The world's `info` (ate, fainted, bumped) may be logged; no agent reads it.

## Seeds (never used before)
- Q1: 620, 621, 622. Q2 and Q3: evaluation seeds 600-609, each run once. No tuning seeds: nothing is tuned.
- Seeds 0-9, 100-109, 200-215 and 300-309 are not used.

## Q1: method and pass rule
Classical conditioning with the critic class used in Q3 and the same gamma, lambda, alpha. Stimulus: complete serial
compound (one feature per step since cue onset, 20 steps), cue at step 0, reward 1 at step 10, inter-trial interval
uniform 20-40 steps with all features 0. 300 paired trials, then 1 omission trial. Per seed:
- (a) delta at reward on the last paired trial < 0.2 x delta at reward on trial 1;
- (b) delta at cue onset on the last paired trial > 0.5 x delta at reward on trial 1;
- (c) delta at reward time on the omission trial < -0.5 x delta at reward on trial 1.
**Pass: all three on 3/3 seeds.** Fail: stop; Q2 may still run, Q3 does not. This is a check of the critic, not a
new finding: TD models are known to do this.

## Q2: method and pass rule
`benchmarks/learnability.py` unchanged except one switch: the value passed as `done` is `False` at every step.
Settings are the committed ones (`learnability_settings.json`, LIN/abi: alpha 0.03 for 20 000, 0.1 for 100 000 and
500 000). Same maze (C0), evaluation (frozen weights, epsilon 0.05, 50 000 steps, separate world) and rule:
a cell **learns** if paired with random on 10 seeds: >= 8/10 better, 95% CI upper end < 0, ratio <= 0.75.
Also run: LIN with the flag on the same seeds (reference, to measure the flag's effect).
DQN without the flag is run at 20 000 and 100 000 only if the smoke test puts all DQN jobs under 2 worker-hours.

Registered readings:
- LIN no-flag learns at some budget: ABI's signals are enough for a linear TD learner with traces at that budget.
- LIN no-flag learns at no budget, LIN flag does: the flag did part of the work. Q3 is still run only on the owner's
  yes, since a linear learner then also fails.
- Neither learns on these seeds: report, no Q3.

## Q3: method and pass rule
Same harness as Q2 so the numbers compare directly: train online in the `train` world for B steps, then evaluate a
copy with plasticity and critic **off** in the separate `eval` world for 50 000 steps. ABI keeps its own motor noise
(no epsilon). Arms `td_intero`, `exd_intero`, `exd_frozen`, seeds 600-609.
- B is set by the owner after Q2, from the measured cost: one ABI learning life runs ~113 steps/s on the cloud
  machine (2 cores), so 100 000 steps ~15 min and 500 000 ~74 min per life.
- **td learns:** the Q2 rule against random. **The critic helps:** `td_intero` has fewer faints than `exd_intero`
  on >= 8/10 seeds with the paired 95% CI upper end < 0.
- Energy bill per arm: spikes and synaptic events per world step (`net.energy()`).

## Stop rule and time limit
- No constant is changed after a run. No seed is run twice. Failed, invalid and stopped runs are reported.
- Work under this protocol stops on 2027-01-05, the date of the rung-1 rule. This protocol uses no seeds 0-9 and
  does not change that rule.
- No push without the owner's permission for that push.

## Deviation D1 (2026-12-20, approved by the owner in chat: "ha"), written before its run
Q1 failed by check (b) on seeds 620-622 (`RESULTS_TD_CRITIC.md`). The cause was the check's design, not shown to be
the critic: in a task that never ends, the inter-trial interval itself predicts reward, so the cue adds only part of
the reward's value. Check (b) is replaced; (a) and (c) are unchanged:
- **(b') on the last paired trial, delta at cue onset > 0.2 and > 10 x delta at reward.**
- New seeds **623, 624, 625**, each run once. Pass: (a), (b') and (c) on 3/3 seeds. Seeds 620-622 stay FAIL.
- Q3's stop rule now reads: Q3 runs if Q1 passes under D1. Its life length and machine are the owner's choice.
