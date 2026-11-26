# Protocol — fix bench for the delayed-reward break (bridge F2a)
(pre-registered 2026-11-26, before the code exists and before any run)

## Why
Bridge bench, seeds 0-9, arm `external` (`research/RESULTS_BRIDGE.md`, run `results/abi_bridge/20261125-222058`,
commit d4c49c4): reward delayed by j trials, median `correct` 0.98 / 0.90 / 0.69 / 0.51 at j = 0 / 1 / 2 / 5
(0 / 350 / 700 / 1 750 ms after the choice window). LEARNED 10/10, 8/10, 4/10, 1/10: the break point is
j = 2, 700 ms. The frozen eligibility trace is tau_c = 200 ms, so at 700 ms the trace of the deciding spikes
is down to about exp(-700/200) = 3 % of its value. Arm `on` breaks at j = 2 too (3/10).

## Hypothesis
The F2a break is the trace being too short for the delay. Izhikevich (2007), the rule this brain uses,
solved delays of 1-3 s with tau_c = 1 s, and 1 000 ms is the default of the substrate (`abi/net.py`,
`Plasticity.tau_c`). At tau_c = 1 000 ms the trace of the deciding spikes is still about 50 % at 700 ms.

Known risk, written before the run: in the operant tuning log (`research/RESULTS_OPERANT.md`), the standard
Izhikevich constants including tau_c = 1 s were at chance, but four constants were changed together there, so
the effect of tau_c alone is not known. A longer trace also leaves more eligibility on the j choices made in
between, which are unrelated to the reward, so the credit is diluted.

## Mechanism T — one constant, fixed now from the literature, never tuned
`tau_c = 1000.0` ms instead of 200 ms. Everything else is the frozen operant `Config` (commit 17b847e). The
brain, task, schedule, reward rule and random streams are the bridge bench (`abi/bridge.py` at d4c49c4),
unchanged. No other fix is combined with T in this protocol.

## Conditions and arms
- Deciding, arm `external`: `T/base`, `T/F2a_j1`, `T/F2a_j2`, `T/F2a_j5`.
- Reported next to them, arm `on`: the same four conditions.
- Side report, not deciding, arm `external`: `T/F3_n8`. It shows whether a longer trace makes the crowded-input
  break worse before any combination with the F3 fixes.
- No `off` arm: with plasticity off the trace is not used, so the brain is the bridge brain, whose `off` arm is
  already measured (below 0.80 on 10/10 at every level).

## Seeds
Code check on seeds 100-101, `T/base` and `T/F2a_j2`, arm `external` (logged, not deciding). The measurement is
ONE run of every condition on seeds 0-9, listed with its commit in `research/RESULTS_FIX_F2A.md`. While another
bench is running on this machine, at most 1 worker.

## Criteria (fixed now; LEARNED as in the bridge bench)
- LEARNED = `correct` (last 100 choices of `learn`) >= 0.80 on >= 8 of 10 seeds, arm `external`.
- T FIXES the F2a break when `T/base`, `T/F2a_j1` and `T/F2a_j2` are all LEARNED.
- `T/F2a_j5` (1 750 ms, beyond the 1 s trace) is reported; if it is also LEARNED, T fixes every registered level.
- `reversal`, arm `on` and `T/F3_n8` are reported; they do not decide.

## How the result will be read (written before seeing it)
- T FIXES: T is carried into a combination bench, a new protocol where F3 n = 8 and F2a j = 2 are present
  together, with the F3 fix that passes its own bench.
- `T/base` is not LEARNED: a longer trace costs the base task. 200 ms was part of what made the operant task
  work, and the trace length is not the fix. The next protocol must give credit across the delay some other way.
- `T/base` LEARNED but `T/F2a_j2` not: a longer trace alone is not enough. The likely obstacle is credit
  diluted onto the choices in between; this is an interpretation, not shown here.
- `T/F3_n8` well below the bridge's 1/10, or its median well below 0.56: noted as a cost to weigh in the
  combination bench. It does not change the reading above.
- In every case: passing here is evidence for the maze, not proof.
