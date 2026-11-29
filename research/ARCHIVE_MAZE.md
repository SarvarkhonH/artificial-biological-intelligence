# ABI maze track: ARCHIVED (2026-11-29, owner's decision)

- **What is archived:** the attempts to make the ABI brain learn to find food in the rung-1 maze.
- **How it was decided:** after the learnability check, the owner was asked "archive or continue?". They answered
  with a pasted text that recommends archiving. This record treats that text as the decision.
- It is an owner decision about direction, made after the results were known. It is not a registered stop rule.
- **It does not show that the ABI idea is wrong, or that ABI cannot learn this maze.** ABI's overall research goal
  stays. Its next direction will be reviewed separately.

## Why
1. **No ABI configuration was shown to learn foraging here.** See the table below.
2. **The last changes did not isolate the cause.** More parameters, rewards or mechanisms, without a new scientific
   question, risk repeating the same test.
3. **The learnability check does not show where the gap is.** It gives no specific mechanism to try next.
4. **That check has an information confound.** In training, the standard learners used the world's `fainted` flag,
   which ABI does not get. The owner's text calls this a "reward-information confound". More exactly, the flag is in
   the learning target for both rewards. The R-abi reward itself does not use it. The flag's effect was not isolated.

Points 1 and 4 were stated as archive reasons in the text the owner sent to the evolution-track session. That session
added point 4 and this note after f4bcdad. The text also says the experiments could not reliably answer whether ABI
can learn to find food. **This covers only this implementation, this world and these experiments.** Each registered
"not shown" result below still stands. So does the narrow bump result, which is not food-finding.

## What was tried
Seeds 100-109 are tuning seeds. "Not shown" means the registered criterion was not met. It does not prove there was
no learning.

| step | result | record |
|---|---|---|
| First configurations, D1, D2, operant settings (about 25 configurations in all; the first two groups used seeds 100-101 only) | not shown | `RESULTS_RUNG1_WORLD.md` |
| D3: B+A | not shown: better than frozen on 3/10 | `RESULTS_RUNG1_WORLD.md` |
| D4: input-sum target for A (4 arms) | not shown: best 6/10, 7 needed | **branch `rung1-world` only**, 87ee7b9, same file name |
| Expansion layer H + direct path | passes both bridge tasks (10/10 each); maze not shown: 4/10 | `RESULTS_EXPAND.md`, `RESULTS_EXPAND_DIRECT.md` |
| C0-C7: changes to pain, food, reward and trace | not shown in any condition: best 6/10 | `RESULTS_MAZE_SIGNAL.md` |
| Bump confirmation, seeds 0-9, run once | **confirmed, narrow:** fewer bumps on 10/10 seeds, about 88% of it from moving forward less. No clear change in faints or food | `RESULTS_BUMP_CONFIRM.md` |
| H2: innate prior | **stopped by the owner before step 3: neither confirmed nor refuted** | `RESULTS_INNATE_PRIOR.md` |
| Learnability check (standard learners, not ABI), seeds 300-309, run once | 9 of 12 cells pass | `RESULTS_LEARNABILITY.md` |

The tuning protocols are kept beside these files.

## What the learnability check does and does not show
- Standard learners learned this maze with these observations as policy input, **plus the world's `fainted` flag in
  the learning target, for both rewards.** ABI does not get that flag. The size of its effect is unknown.
- So it is **not an equal-terms comparison with ABI**. It does not show that R-abi alone is enough, or where the gap
  is. ABI was not run on those seeds.
- The "Post-test correction" in `RESULTS_LEARNABILITY.md` overrides the earlier wording and the title of fcf2f69.

## What is kept
- Nothing was deleted. All code, protocols, results and failed or invalid runs stay, including
  `INVALID-D1-20261127-202907-C2` and the mislabeled commit 8e6586f.
- **The written record spans two branches:** `exp/expand` (this one) and `rung1-world` (the D4 result). Keep both.
- **The raw files are not in git.** `results/` is ignored, so they exist only on the owner's computer, in the two
  checkouts:
  - `abi/results/rung1_world` (53 files) and `abi/results/benchmarks` (114);
  - `abi-wt-expand/results` (80).
- `ARCHIVE_MAZE_SHA256.txt` lists the SHA-256 of those 247 files. It detects changes, but **it is not a backup**.
- **Do not remove the `abi-wt-expand` worktree before copying its `results/`.** Removing it would delete them.
- The learners' code and docstring are unchanged since the test (3a196a2).
- Seeds 300-309 are spent. The bump confirmation, earlier bench evaluations and rung-1 reference arms used 0-9.

### Update for the open record (2026-11-29)
The text above describes the files when the track was archived. Since then:
- copies of all 382 raw files, including the critic and non-maze results, have been added in `raw_results/`;
- the branch `archive/open-record` merges `exp/expand`, `rung1-world` and `exp/critic`, so the D4 result is here too;
- `RESULTS_CRITIC.md` has been added. The critic is not a maze result.

The originals have not been changed. See `OPEN_RECORD.md`.

## While archived
- No new tuning or runs, and no rerun without the faint flag. No code deletion. No push without the owner's
  permission for that push.

## Reopening
Only the owner can reopen this track, and only for a **new scientific question or a stronger mechanism**. Another
parameter change is not enough. Before any code or run, a new protocol must:
1. ask one narrow question and say how it differs from the steps above;
2. set the pass criteria, a stop rule and a time limit;
3. name new evaluation seeds that have not been used in any run;
4. list every signal each agent and learner gets, **including in its learning target**, so the faint-flag mistake is
   not repeated;
5. be approved by the owner.
