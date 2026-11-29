# Protocol: can a standard learner learn the C0 maze at all?
Pre-registered 2026-11-29, BEFORE any code or run for it. The owner approved the check ("Yes, test it").
Time box: 2 days. Whatever the result, no new ABI mechanism is tried in this maze under this protocol.

## Why
- About 25 configurations, plus conditions C0-C7, did not show ABI learning to forage in this maze.
- The oracle shows that the maze is solvable **with full knowledge of the world**. No learner that uses only the
  agent's senses was ever tested here. So we cannot tell whether the limit is our brain, our reward signal, the
  amount of experience, or the world.
- In the seeds 0-9 bump run, the learning arm ate about 12 times per 20 000-step window and had 364 800 plastic
  synapses.
- **The learners here are measuring instruments, not ABI components.** DQN uses backprop. That is allowed for a
  baseline, and none of this code may enter `abi/`.

## World (unchanged C0)
- `maze_signal.world_config("C0")`, layout `maze_signal.layout("C0", seed, "on")`, smell on.
- One maze per seed; training and evaluation use the same maze. This tests learning within one life, as for ABI. It
  does not test generalisation to new mazes.
- Policy input: the same observation vector ABI gets, with ABI's two recodings (closeness = 1 - distance,
  hunger = 1 - energy). No position, heading or map. No memory, and no frame stacking.

## Learners
1. **LIN:** linear Sarsa(lambda = 0.9) with accumulating traces on the observation plus a bias. The step size is
   divided by the squared norm of the features.
2. **DQN:** double DQN.
   - MLP 128-128 (ReLU), Adam, Huber loss, batch 64;
   - replay of 100 000 steps, 5-step returns, learning starts at step 1 000;
   - target network copied every 1 000 updates.
- Both: discount 0.99; epsilon falls linearly from 1 to 0.05 over the first 5 000 steps, then stays at 0.05.
- A faint ends the return (no bootstrap across the teleport).

## Two reward signals
- **R-abi:** exactly ABI's raw dopamine (`ABIAgent._dopamine` with the D3 config, before the running baseline),
  computed from the observed energy and pain.
- **R-task:** food energy gained / 0.35, minus 1 per faint. It uses the world's `ate` and `fainted` flags, for the
  reward only. This is privileged information that ABI does not get, so it can only show whether a better-aligned
  signal would help.

## Seeds (seeds 0-9 and 100-109 are not used)
- 900: crash and speed checks only. Its scores are not used for any choice.
- 210-212: positive control.
- 200-203: choosing settings.
- **300-309: the test, run once, after all settings are frozen and committed.**

## Positive control (must pass before tuning starts)
- Purpose: a bug in a learner must not be read as "the maze cannot be learned".
- Easy world:
  - `kind="arena"`, 15 x 15, no obstacles, no hazards;
  - 12 food items, regrowing after 50 steps.
- DQN with R-task (lr 1e-3, 1 update per step), 100 000 steps, seeds 210-212.
- Pass: food/1k at evaluation is at least 1.5x random's on 3/3 seeds.
- If it fails, the code may be debugged and the control repeated. Every attempt is logged in the results. If no
  version passes within the time box, the result is "instrument not validated", and nothing is concluded about the
  maze.
- The control validates only DQN with R-task. LIN and R-abi rest on unit tests.

### Deviation D1 (2026-11-29, after control attempt 1 failed 2/3, BEFORE any diagnosis run)
- The failure is diagnosed on the control seeds 210-212 only. Nothing is run on seeds 200-203 or 300-309.
- The first diagnosis is fixed now:
  - (i) the attempt-1 setting again, with evaluations at 20k, 40k, 60k, 80k and 100k. The 100k numbers must equal
    attempt 1's, which checks reproducibility. The curve shows whether the policy never learns or is unstable;
  - (ii) the same with lr 3e-4, the other learning rate in the registered grid.
- **Stricter than before:** seeds 210-212 are now used for debugging, so they cannot validate a changed learner.
  - Any change is written as its own dated deviation, then validated on **fresh seeds 213-215**, run once for that
    change, with the same 1.5x on 3/3 seeds.
  - If that run fails, the instrument is "not validated" and the check stops. There is no second set of fresh seeds.
- Any change to DQN applies to every later stage, and it is frozen before tuning starts.

### Deviation D2 (2026-11-29, after the D1 diagnosis, BEFORE any run on seeds 213-215, 200-203 or 300-309)
- What the diagnosis showed (numbers in `RESULTS_LEARNABILITY.md`):
  - attempt 1 reproduces exactly;
  - at lr 1e-3, DQN learns but is unstable. On seed 210, food/1k rises to 12.8 at 60k and falls to 6.0 at 100k. No
    code bug was found. "Unstable" describes the curve; the cause was not isolated;
  - at lr 3e-4, all 3 debugging seeds are at least 4x random at 100k. At 20k only 2/3 reach 1.5x, while lr 1e-3
    reaches 1.5x on 3/3.
- **Changes** (learner code unchanged, no new parameter):
  1. The control setting is now DQN, lr 3e-4, 1 update per step. Its one validation run is on **fresh seeds 213-215**,
     with the same pass rule.
  2. **DQN's S100 is fixed to exactly that setting** for both rewards, and is no longer chosen by tuning. So the long
     budgets never use a DQN setting that failed the control or was never tested in it.
  3. DQN's S20 is still chosen from the full grid, because lr 1e-3 did better at 20k. LIN is unchanged.
- **Limits that remain, stated now:**
  - the control validates DQN only with R-task, only in the easy world, and only at 100k. The 20k and 500k budgets
    are not validated;
  - so a DQN null at 20k is weak evidence. The third reading ("too little experience") is at most "consistent with";
  - single checkpoints are noisy. The test scores one checkpoint per budget, as registered.
- If the 213-215 run fails, the check stops with "instrument not validated".
- Record: commit 8e6586f is titled "D2", but it holds only the D1 diagnosis results and script. The edit script that
  should have added this text and the code failed, and the commit still went through. No run used it. This commit
  adds D2.

## Settings grid (seeds 200-203, 100 000 steps, both rewards)
- LIN: step size in {0.003, 0.01, 0.03, 0.1}.
- DQN: learning rate in {3e-4, 1e-3} x updates per step in {0.25, 1}.
- For each learner x reward pair, two settings are chosen by the lowest mean evaluation faints/1k (ties go to the
  first value listed, in the order above):
  - **S20**, from the 20 000-step checkpoint, used for the 20 000-step budget;
  - **S100**, from the 100 000-step checkpoint, used for the 100 000 and 500 000-step budgets.

## Test (seeds 300-309, once)
- Budgets: **20 000** steps (ABI's window length), **100 000** and **500 000**.
- **Evaluation of a checkpoint:** weights frozen, epsilon 0.05, 50 000 steps in a separate world with the same maze.
  Random, smell-reflex and the untrained learner are evaluated the same way, with the same world seed.
  - ABI was scored online while learning. So the learner's online faints over its first 20 000 steps are also
    reported (descriptive), next to a 20 000-step random life.
- **A learner x reward pair "learns" at a budget only if all three hold:**
  1. faints/1k is below random on **>= 8/10** seeds;
  2. the paired 95% t-interval of (learner - random) is below 0 (df 9, t = 2.2622);
  3. mean faints/1k is **<= 0.75x** random's mean. This stops a tiny effect from counting. For scale,
     smell-reflex had about 0.72x on seeds 0-9.
- Also reported: food/1k, each seed, the untrained learner, and smell-reflex.
- There are 4 pairs x 3 budgets = 12 tests, and no multiplicity correction. If only one cell passes, it is called
  "weak, needs replication", and the matching reading below is marked weak too.

## Readings (fixed now; the first row that matches is used)
| outcome | reading |
|---|---|
| some R-abi pair learns at 20 000 | The senses, ABI's reward and ABI's budget are enough for a standard learner, so the gap is in our brain or rule |
| only R-task learns at 20 000 | The senses and budget are enough. ABI's reward signal is a likely part of the problem, though R-task also uses privileged flags |
| none at 20 000, some pair learns at 100 000 or 500 000 | Consistent with too little experience per life. It does not show that ABI would learn with more steps |
| no pair learns | These learners did not learn it either. This does not prove that the maze cannot be learned (no memory, small grid, one discount), but we stop spending time on this maze |

- None of these readings says anything about consciousness or about the long-term goal.

## Rules
- At most 2 worker processes, 1 torch thread each. No push.
- The runner refuses to run the test seeds without a committed settings file, or when a test run already exists.
- Only a crash allows a rerun. It must use the same code and be logged. Any other change is a dated deviation, written
  before the run it affects.
- If the test does not fit in the time box, it is reported as incomplete. Budgets or seeds are not dropped
  after looking at results.

## Owner decision (2026-11-29; given in this session while tuning ran, before any test run)
- After the test on seeds 300-309, no new tuning chain is started, whatever the result.
- All 12 registered cells (learner x reward x budget) are reported, not only the best one.
- Criteria, seeds, settings rules and the readings table above are unchanged.
