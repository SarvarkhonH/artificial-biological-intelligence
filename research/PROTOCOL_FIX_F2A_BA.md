# Protocol — the B+A brain on delayed reward (bridge F2a)
(pre-registered 2026-11-26, before the code exists and before any run)

## Why
- Bridge F2a, seeds 0-9, arm `external` (`research/RESULTS_BRIDGE.md`): the break point is j = 2 (700 ms),
  LEARNED 10/10, 8/10, 4/10 and 1/10 at j = 0, 1, 2, 5.
- A longer trace (T, tau_c 1000 ms) did not fix it: j = 2 reached 5/10, with costs elsewhere
  (`research/RESULTS_FIX_F2A.md`).
- The B+A brain fixes F3 at every registered level, n = 8, 32 and 128, all 10/10
  (`research/RESULTS_FIX_F3_PAIRS.md`, brain at cd0a1a6). Before B+A is carried to the maze, which also has
  delayed reward, it must be measured on delayed reward.

## Question
Does the B+A brain, unchanged, learn with a reward delayed by j = 1, 2, 5 trials?

## What B does under delay (stated before the run; it can go either way)
- B zeroes the eligibility onto non-chosen pools at the end of EVERY choice window. With delay j, the dopamine
  for choice t arrives after choices t+1 ... t+j, and each of their gates also zeroes the eligibility that
  choice t left on the pool not chosen at that later trial.
- If a later choice goes to the same pool as choice t, the credit of t survives, and the eligibility on the
  other pool is removed, which protects it.
- If a later choice goes to the other pool, the credit of t is erased before its dopamine arrives.
- With two cues in random order and a brain that has started to learn, later choices go to the other pool
  about half the time, so B may cut credit as often as it protects it. A is untouched by the delay; it
  shifts weights after every trial.

## Brain and task — nothing new
- Brain: `fix_pairs.Brain(cfg, seed, arm, n_extra=0, m=2, mechs=("B", "A"))`, imported at commit cd0a1a6,
  not copied and not edited. Constants: the frozen operant `Config` (17b847e).
- Task, reward rule (`bridge.RewardRule`, delay j) and random streams: `abi/bridge.py` at d4c49c4, as in
  bridge F2a. No extra channels, as in bridge F2a.
- No new constant.

## Conditions and arms
- Deciding, arm `external`: `BA/base`, `BA/F2a_j1`, `BA/F2a_j2`, `BA/F2a_j5`.
- Reported next to them, arm `on`: the same four.
- No `off` arm: with plasticity off, B and A do nothing and the brain is the bridge brain, whose `off` arm is
  already measured.

## Seeds
Code check on seeds 100-101, `BA/base` and `BA/F2a_j2`, arm `external` (logged, not deciding). The
measurement is ONE run of every condition on seeds 0-9, listed in `research/RESULTS_FIX_F2A_BA.md`.

## Criteria (fixed now; LEARNED as in the bridge bench)
- LEARNED = `correct` (last 100 choices of `learn`) >= 0.80 on >= 8 of 10 seeds, arm `external`.
- B+A FIXES the F2a break when `BA/base`, `BA/F2a_j1` and `BA/F2a_j2` are all LEARNED.
- `BA/F2a_j5` is reported; if it is LEARNED too, every registered level passes.
- `reversal` and the `on` arm are reported; they do not decide.

## How the result will be read (written before seeing it)
- FIXES: B+A covers both F3 and F2a. The maze carry-over can go ahead with that evidence; it is a separate
  protocol in the other bench.
- Not fixed, but `BA/F2a_j2` is not worse than the bridge (>= 4/10): B+A does not help with delay and does no
  harm. Delay stays an open break; the maze carry-over may still go ahead, with delay named as a known gap.
- Worse than the bridge at j = 1 or j = 2 (fewer seeds LEARNED): B cuts delayed credit as described above. This
  is a cost to resolve before or alongside the maze, and the next protocol must target the gate under delay.
- In every case: passing here is evidence for the maze, not proof.
