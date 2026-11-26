# Protocol — a learned dopamine signal (critic) for rare and delayed reward
(pre-registered 2026-11-26, before the code exists and before any run)

## Why
- Bridge bench, seeds 0-9 (`research/RESULTS_BRIDGE.md`): delayed reward breaks at F2a j = 2 (700 ms, 4/10),
  rare reward is marginal at F1 p = 0.5 (7/10) and poor at p = 0.2 (4/10) and p = 0.05 (1/10).
- A longer actor trace (tau_c 1000 ms) did not fix the delay (`research/RESULTS_FIX_F2A.md`, j = 2 5/10).
- In both factors the actor's dopamine is the raw reward: it is absent on most trials (F1) or lands on the
  wrong, fresher eligibility tags (F2a). A critic that learns which (cue, action) pairs predict reward can give a
  dopamine signal on EVERY trial, at the trial's own pause, where the deciding tag is still fresh.

## The critic (what is built; abi/critic.py)
Choice of design, simplest that can work here:
- TD(0) on trials cannot help F2a: the cues between a choice and its reward are random and independent, so no
  state links them and bootstrapping passes no credit. A critic must hold its own long memory of the pair it
  must value. So the critic is a Monte-Carlo-like (TD(lambda = 1)-like) learner with a long eligibility trace.
- The value must depend on the action (both cues are rewarded equally often), so it is an action-value (Q)
  critic: value units v[c, p], one per input channel c and motor pool p (striatal action-value cells,
  Samejima et al. 2005). The conjunction is formed by the efference copy of the choice, the same signal that
  mechanism B already uses.
- It is rate level, not spiking: a spiking VTA population failed in this substrate before (pavlov.py logged
  failure: post-inhibitory rebound), and a rate critic isolates the question "does a learned dopamine signal
  help" from spiking-critic tuning. A spiking version is follow-up work only if this works.

Per trial (cue c, chosen pool a, food r in {0, 1} in this trial's pause):
1. at the end of the choice window: critic tag e *= exp(-350 / tau_v); e[c, a] += 1 (pre = lit channel,
   post = efference copy; silent channels have pre = 0)
2. value of this trial: V = w[c, a] (read before learning)
3. actor dopamine: signal = da_fixed x (r + kappa x V), then the brain's existing baseline subtraction
   (running mean over 20 trials) and pulse at the first ms of the pause, exactly as the bridge brain does with
   signal = da_fixed x r. With kappa = 0 the brain is the B+A brain (tested).
4. critic learning: w += eta x (r - r_bar) x e, w clipped to [0, 1], w starts at 0; r_bar = running mean of r
   (tau 20 trials, as the existing baseline), updated after.
Constants fixed now: tau_v = 2000 ms (covers j = 5 = 1 750 ms: the deciding tag keeps 0.42), w in [0, 1].
Tuned (grid below): kappa, eta.

## Brain and task
- Actor: `fix_pairs.Brain(cfg, seed, "external", n_extra=bridge.N_BUILT, m=2, mechs=("B", "A"))` with all 128
  extra channels silent, as `BA/F3_n0` and `BA/n0_j*` (`research/PROTOCOL_FIX_F2A_BA.md` A1). Frozen operant
  `Config`. Reward rule `bridge.RewardRule` (p, j, k), same streams and draw order as `fix_f2a_ba.life`.
- Speed: silent channels never spike, so their 5 120 neurons only matter as A's weight reservoir. The code may
  use an exact equivalent that simulates the 130 active neurons and keeps the silent weights as an array under
  A. It is used only if a test shows identical choices and identical weights to the full brain over >= 100
  trials; otherwise the full brain is used.
- Only the `learn` phase (1 000 trials) is run; reversal is not run (compute, other sessions share the CPU).

## Arms
- `CR`: critic on (tuned kappa, eta).
- `BA`: the same brain, kappa = 0 (no critic): the baseline, same seeds.
- `off`: plasticity off. Without plasticity nothing depends on reward, so one condition (j = 0) stands for all.

## Conditions
- Step 1: `j0`, `j2`, `j5` (F2a delay) and `p0.2`, `p0.05` (F1 probability), arms `CR` and `BA`; `off` at `j0`.
- Step 2, only if step 1 shows clear improvement (rule below): `k3` (F2b chain), arms `CR` and `BA`.

## Seeds (repository rule: no evaluation seeds 0-9 in this protocol)
- Tuning: seeds 100-101 only. Grid fixed now: kappa in {1, 4} x eta in {0.02, 0.1}, conditions `j2` and
  `p0.05`. Pick the pair with the highest mean `correct` over these 4 lives; tie -> smaller kappa, then smaller
  eta. Then one sanity life set `CR/j0` on 100-101 (logged, not deciding). Debug runs of the code are also on 100-101.
- Measurement: seeds 102-109 (8 seeds), each condition and arm run once with the frozen constants. Seeds 0-9
  stay unspent.

## Criteria
- `correct` = accuracy over the last 100 trials of `learn`; a seed passes at >= 0.80 (bridge bench).
- LEARNED = >= 7 of 8 seeds pass (the bridge's 80 %, rounded up).
- Validity: `off` passes on <= 1 of 8 seeds, and `CR/j0` is LEARNED (the critic does not break the base task).
- Clear improvement on a factor: at one or more of its levels, `CR` passes on >= 3 more seeds than `BA`, and `CR`
  is not worse than `BA` (fewer seeds) at any of its levels.
- Step 2 runs only if F2a AND F1 both clearly improve.

## How the result will be read (written before seeing it)
- Both improve: a learned action-value dopamine signal fixes the credit the raw reward cannot give, for rare and
  for delayed reward, on this task. Next would be a spiking critic and the maze; the eval seeds 0-9 would be a
  separate, owner-approved run.
- Only F1 improves: the critic densifies rare reward but its own long trace does not separate the deciding pair
  from the intermediate ones well enough; delay stays open.
- Only F2a improves, or neither: reported as is; the critic is not carried forward in this form.
- 8 seeds per arm: a 3-seed difference is the smallest effect this design calls real; smaller differences are
  reported as "no clear difference", not as trends.

## Deviations
(none yet)
