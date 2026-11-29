# Open record: what is confirmed, what is not, and how to check it

Prepared 2026-11-29. The maze track is archived ([why](ARCHIVE_MAZE.md)). Failed, invalid and stopped experiments
are kept, along with mistakes and their corrections. **No new experiment was run for this record.**

## 1. Status of each result
"Met" means that the registered criterion was met. It does not mean the result has been independently replicated.

**Measured on evaluation seeds 0-9**

| result | status | report |
|---|---|---|
| Operant learning and reversal | **met**: `on` 10/10, `external` 10/10, `off` 0/10, `random` 0/10. A known effect, not a new one | [operant](RESULTS_OPERANT.md) |
| Bridge bench: which step towards the maze breaks learning | measured. Breaks include delayed reward and crowded input | [bridge](RESULTS_BRIDGE.md) |
| B+A with 8 extra input channels | **met**: 10/10 (B alone 5/10, A alone 4/10). The pair was chosen after single-mechanism results on these same seeds, so this is not independent | [pairs](RESULTS_FIX_F3_PAIRS.md), [single](RESULTS_FIX_F3.md) |
| Longer trace for 700 ms delay | **not met**: 5/10 | [F2a](RESULTS_FIX_F2A.md) |
| B+A for 700 ms delay | **not met**: 4/10, the same as the bridge | [F2a B+A](RESULTS_FIX_F2A_BA.md) |
| Fewer wall bumps in the maze | **confirmed, narrow**: 10/10 seeds, about 88% of it from moving forward less. Not foraging | [bump](RESULTS_BUMP_CONFIRM.md) |

**Measured on other seeds only**

| result | status | report |
|---|---|---|
| Learning to forage in the maze | **not shown** in any tested configuration | [world](RESULTS_RUNG1_WORLD.md), [C0-C7](RESULTS_MAZE_SIGNAL.md), [archive](ARCHIVE_MAZE.md) |
| Expansion layer + direct path | passes both bridge tasks (10/10 each), maze 4/10 | [direct](RESULTS_EXPAND_DIRECT.md), [first version](RESULTS_EXPAND.md) |
| Learned critic | helps delayed reward, hurts 20% reward. Not tested in the maze | [critic](RESULTS_CRITIC.md) (late report) |
| H2, innate prior plus learning | **stopped before step 3**: neither confirmed nor refuted | [H2](RESULTS_INNATE_PRIOR.md) |
| Standard learners (not ABI) in the maze | 9 of 12 cells pass, but **not on equal terms with ABI** | [learnability](RESULTS_LEARNABILITY.md) |

The speed test is a hardware measurement, not a learning result. Some of its numbers are **unverified**. Read the
correction at the top of [its report](RESULTS_SPEED.md) first.

**Hypotheses, not findings:** why ABI did not learn to forage, whether its own reward is enough, whether the critic
would help in the maze, and whether evolution can find lifetime learning. None of these has been established.

## 2. Mistakes and corrections
| mistake | where it is recorded |
|---|---|
| The learnability check was first read as a fair comparison. Its learners used the `fainted` flag in their learning target, and ABI does not get it | "Post-test correction" in [RESULTS_LEARNABILITY.md](RESULTS_LEARNABILITY.md). It overrides the earlier wording and the title of fcf2f69 |
| Commit 8e6586f is titled "D2" but holds only D1 | [PROTOCOL_LEARNABILITY.md](PROTOCOL_LEARNABILITY.md) |
| An invalid run, `INVALID-D1-20261127-202907-C2` | kept, not used ([RESULTS_MAZE_SIGNAL.md](RESULTS_MAZE_SIGNAL.md)) |
| A failed process check was read as "0 processes", so some speed numbers are unverified | [RESULTS_SPEED.md](RESULTS_SPEED.md) |
| Two check seeds gave a misleading picture (A 2/2, B 0/2; later 4/10 and 5/10) | [RESULTS_FIX_F3.md](RESULTS_FIX_F3.md) |
| The critic run had no report | [RESULTS_CRITIC.md](RESULTS_CRITIC.md) |

This table lists the main ones. Each protocol and report also lists its own deviations.

## 3. Raw results
[`raw_results/`](../raw_results) holds all 382 files found in the three local `results/` folders on 2026-11-29:

| published folder | copied from | files |
|---|---|---|
| `rung1-world/` | `abi/results` (branch `rung1-world`) | 288 |
| `exp-expand/` | `abi-wt-expand/results` (branch `exp/expand`) | 80 |
| `exp-critic/` | `abi-wt-critic/results` (branch `exp/critic`) | 14 |

- The reports use the original `results/...` paths. Look for the same path inside these folders.
- **One edit:** in 38 `.log` or `.err` copies, the Windows user name in file paths was replaced with `USER`. The
  other 344 copies are unchanged. [RAW_RESULTS_REDACTIONS.tsv](RAW_RESULTS_REDACTIONS.tsv) gives both hashes for
  each edited file.
- [RAW_RESULTS_SHA256.txt](RAW_RESULTS_SHA256.txt) covers all the published copies. To check them, run this from the
  repository root: `sha256sum -c research/RAW_RESULTS_SHA256.txt`
- [ARCHIVE_MAZE_SHA256.txt](ARCHIVE_MAZE_SHA256.txt) is the earlier list, covering 247 **unedited originals** at
  their old paths. It cannot be run directly on this folder, and the edited logs will not match it.
- Hashes show whether a file has changed since it was listed. They do not prove that an experiment was correct.

## 4. How to reproduce a result
1. Find the experiment's report. Where it has a run registry, use the exact command and commit given there.
2. Check out that commit **in a separate clone**: `git checkout <commit>`. Do not use the newest code for an old run.
3. Install the packages listed in the README, then run the command. New output goes to `results/`, which Git ignores.
4. Compare it with the matching file in `raw_results/`. Timing fields will differ.

**Limits:**
- There is no lock file with exact package versions. Other versions or hardware may give different results.
- The experiments were not rerun for this record.
- Running old seeds again checks reproducibility. It is not new evidence. Seeds 0-9 and 300-309 are spent.
- The GPU speed test also needs its own CUDA environment.

## 5. Git history
- This branch merges `exp/expand`, `rung1-world` and `exp/critic`. Their commits were not rewritten, so the commit
  IDs in the reports still work. Protocol commits come before the runs they cover, except where a report says so.
- Commit dates come from the author's own computer. They are **not an independent timestamp**, because the
  experiments were not pushed as they happened.

## 6. Owner's decision, 2026-11-29
- **The old ABI architecture is archived.** Work will not continue by trying to fix it. Its code, results and failed
  experiments are kept.
- **The ABI + evolution question is archived too.** It is no longer an active candidate. It was never run, and none
  of its stop rules was triggered.
- **The wider goal remains:** research towards artificial biological intelligence. Any new approach is separate,
  and will not assume spiking neurons, STDP or dopamine in advance.
- This does not prove that the old architecture cannot work. Its failure to show foraging is also **not evidence for
  any new approach**, which must pass its own tests.
- The decision does not cancel the registered rung-1 rule in
  [PROTOCOL_RUNG1_WORLD.md](PROTOCOL_RUNG1_WORLD.md), including its 2027-01-05 date.
- No new experiment or code is approved. The maze track can be reopened only as described in
  [ARCHIVE_MAZE.md](ARCHIVE_MAZE.md).
