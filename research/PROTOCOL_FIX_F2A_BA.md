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

## Deviations

### A1 — 2026-11-26: the delay is measured on the 128-silent-channel brain (approved by the owner)
State when written: the code (008b192) had run only the registered code check on seeds 100-101 (`BA/base` 0.50
and 0.63, `BA/F2a_j2` 0.44 and 0.49, `results/abi_fix_f2a_ba/20261125-175726-check`). No run on seeds 0-9.

Why: the check showed that without extra channels the B+A brain cannot learn even with no delay. Mechanism A
keeps each motor neuron's input sum at its birth value: 80 inputs x mean 0.05 = 4.0, so the 40 cue synapses
can average at most about 0.10 (confirmed independently by the F3 bench). B+A passed F3 only on the brain with
128 built channels (5 200 inputs, sum about 260), where the cue weights grow by taking weight from the other
channels. The registered conditions would therefore measure that cap, not the delay.

What changes:
1. Brain: `fix_pairs.Brain(..., n_extra=128, mechs=("B", "A"))`, as in `BA/F3_n0`. All 128 extra channels stay
   silent in every trial (no noise channel), as in bridge `F3_n0`.
2. Conditions, arm `external` only: `BA/n0_j0`, `BA/n0_j1`, `BA/n0_j2`, `BA/n0_j5` (j = 0, 1, 2, 5 trials, the
   bridge delay rule). `BA/n0_j0` is the life `BA/F3_n0` of the F3 bench, reproduced exactly (tested).
3. The `on` arm is dropped. It was report-only, and with 5 330 neurons a life takes about 250 s instead of 8 s.
4. Code check: `BA/n0_j2` on seeds 100-101 (logged, not deciding).
5. Criteria unchanged: B+A FIXES the F2a break when `BA/n0_j0`, `BA/n0_j1` and `BA/n0_j2` are all LEARNED.
   For comparison, the bridge reference for delay on this brain without B+A is bridge F2a, which has no extra
   channels; a perfectly matched reference (128 silent channels, no B+A, with delay) is not part of this run.
   The reading of the outcomes stays as written above, with "the bridge" meaning bridge F2a.
6. The caveat about A in the maze (cap binds there: 648 inputs, sum about 32) is noted for the maze protocol; it
   is not tested here.
