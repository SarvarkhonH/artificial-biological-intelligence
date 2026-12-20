# Results: PROTOCOL_TD_CRITIC.md (98680b1)

Runs on the cloud machine (2 cores, 15 GB), 2026-12-19. Raw files: `raw_results/td-critic/`, hashes in
`RAW_RESULTS_TD_CRITIC_SHA256.txt` (`sha256sum -c research/RAW_RESULTS_TD_CRITIC_SHA256.txt`). Each seed run once.

| step | verdict by the registered rule |
|---|---|
| Q1 Schultz check | **FAIL** as registered (0/3, seeds 620-622); **PASS under deviation D1** (3/3, seeds 623-625) |
| Q2 LIN without the `fainted` flag | **learns at 500 000 steps** (10/10, ratio 0.26). Not at 20 000 or 100 000 |
| Q3 ABI + TD critic | **not run yet**. Allowed by D1; life length and machine are the owner's choice |

## Q1 (code f7d0e8e; `python -m abi.td_critic --seeds 620 621 622`; run `td_critic_q1/20261219-181019`)
Delta of the critic; trial 1 reward response is 1.0 on every seed.

| seed | last trial: cue | last trial: reward | omission: reward time | (a) < 0.2 | (b) > 0.5 | (c) < -0.5 |
|---|---|---|---|---|---|---|
| 620 | 0.3852 | 0.0059 | -0.9943 | yes | **no** | yes |
| 621 | 0.3845 | 0.0055 | -0.9942 | yes | **no** | yes |
| 622 | 0.3885 | 0.0063 | -0.9942 | yes | **no** | yes |

So the response left the reward (1.0 -> 0.006), moved to the cue (0 -> 0.385), and omission gave a dip (-0.994).
The registered rule needed a cue response above 0.5, and it was not met.

**Why (post-hoc, descriptive; debugging seed, not an evaluation seed).** With gamma = 0.99 and a task that never ends,
the critic learned that the inter-trial interval is itself worth reward, because another trial always follows:
V(ITI) = 1.642, V(cue) = 2.049, so the cue adds gamma x 2.049 - 1.642 = 0.386. A reward ~41 steps ahead is worth
0.99^41 = 0.662. The 0.5 threshold silently assumed V(ITI) = 0. **This is a mistake in the check's design, mine.** It
is not evidence that the critic is wrong, and it is not evidence that it is right: the verdict stays FAIL. A changed
check needs an owner-approved deviation and new seeds.

## Q1 under deviation D1 (code e8ce995; `python -m abi.td_critic --seeds 623 624 625 --rule d1`; run `td_critic_q1/20261220-153819`)
Check (b') = cue > 0.2 and > 10 x reward, on the last paired trial. Written before this run (protocol, D1).

| seed | last trial: cue | last trial: reward | omission: reward time | (a) | (b') | (c) |
|---|---|---|---|---|---|---|
| 623 | 0.3793 | 0.0050 | -0.9951 | yes | yes | yes |
| 624 | 0.3816 | 0.0062 | -0.9942 | yes | yes | yes |
| 625 | 0.3829 | 0.0071 | -0.9927 | yes | yes | yes |

**PASS on 3/3 under D1.** What it shows: the critic code reproduces the textbook TD pattern (transfer to the cue, dip
at omission). It does not show anything new about dopamine, and it was checked only with an idealised stimulus code.

## Q2 (code 6189456; `python -m benchmarks.learnability tdq2`; run `learnability_tdq2/20261219-181337`, 50 jobs, 6.0 min)
`results.json` SHA-256 e334cfd5d748bc852c252268e6670c528d44117c5e3f8b6834d4f9b9d74cbf2f. Random on the same eval
worlds: 3.30 faints/1k, 0.63 food/1k. Rule: >= 8/10 better than random, 95% CI upper end < 0, ratio <= 0.75.

| cell | faints/1k | ratio | better | mean diff [95% CI] | food/1k | learns |
|---|---|---|---|---|---|---|
| LIN flag 20 000 | 2.82 | 0.86 | 9/10 | -0.47 [-0.82, -0.13] | 0.66 | no |
| LIN flag 100 000 | 2.83 | 0.86 | 8/10 | -0.47 [-1.01, +0.08] | 0.68 | no |
| LIN flag 500 000 | 1.17 | 0.35 | 10/10 | -2.13 [-2.96, -1.30] | 2.34 | **yes** |
| **LIN no flag 20 000** | 3.25 | 0.99 | 5/10 | -0.05 [-0.35, +0.25] | 0.35 | no |
| **LIN no flag 100 000** | 2.75 | 0.84 | 6/10 | -0.54 [-1.38, +0.29] | 0.84 | no |
| **LIN no flag 500 000** | 0.85 | 0.26 | 10/10 | -2.45 [-3.14, -1.76] | 2.73 | **yes** |

Per seed, faints/1k at 500 000 (seeds 600-609): no flag 0.36 0.14 1.48 3.00 0.44 0.16 1.48 0.34 0.52 0.54;
flag 0.36 0.42 0.02 1.56 2.56 2.02 0.08 1.64 2.84 0.16; random 3.44 3.26 3.38 3.16 2.84 3.52 3.28 3.44 3.30 3.34.

**Registered reading:** ABI's signals (observation + R-abi, nothing else) are enough for a linear TD learner with
traces, at 500 000 steps. This resolves the confound in `RESULTS_LEARNABILITY.md` for LIN: the `fainted` flag was not
needed. It does not say anything about DQN (not run here) or about ABI.

**What it means for earlier ABI results (reading, not a new test):** every ABI maze life was 20 000 steps per
window. At 20 000 steps this linear TD learner does not learn either (5/10, ratio 0.99), and at 100 000 not yet.
So the archived "ABI does not learn the maze" result does not show that ABI is worse than a linear TD learner.
ABI was never given a 500 000-step life.

## Q3: not run
- Stopped by the registered rule (Q1 failed). `python -m benchmarks.td_q3 run` refuses to start.
- Smoke only, debugging seed 900, 2 000 steps (`results/td_q3_smoke/20261219-183016`, not evidence): runs, ~107-130 s
  per life with a 50 000-step evaluation.
- **Bug found by the first smoke and fixed before any run:** the evaluation copy was made with `deepcopy`, but the
  agent's `net.run` is a closure over the original network, so the "frozen" copy still ran and trained the
  original. Now the trained agent is frozen in place, and each job asserts that no weight changes during evaluation.
- Measured cost on this machine: one learning life ~113 world steps/s (`exd_intero`), frozen ~470-565.
  At 500 000 steps: ~74 min per learning life; 20 learning + 10 frozen lives with 2 workers ~14 hours.

## Not done
- DQN without the flag (optional in the protocol) was not run.
- No seed was run twice; no constant was changed after a run.
