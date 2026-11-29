# Results: PROTOCOL_LEARNABILITY.md (6449c45)

## Positive control, attempt 1: FAILED (2/3 seeds, 3/3 needed)
- 2026-11-29, code 939fcf8, run `results/learnability_control/20261129-095744`.
- Evaluation after 100 000 training steps:

| seed | DQN food/1k | random food/1k | ratio (>= 1.5 needed) | DQN faints/1k | random faints/1k | DQN bumps/1k | smell-reflex food/1k |
|---|---|---|---|---|---|---|---|
| 210 | 5.98 | 4.40 | **1.36** | 0.58 | 0.48 | **647** | 19.48 |
| 211 | 17.06 | 3.94 | 4.33 | 0.02 | 0.46 | 49 | 19.24 |
| 212 | 12.66 | 3.66 | 3.46 | 0.00 | 0.50 | 0 | 19.38 |

- On seed 210 the evaluated policy chose `forward` in 73% of steps and bumped in 65% of them. It looks stuck against walls.
- Tuning and the test were NOT started. The threshold is unchanged.

## Diagnosis D1 (2026-11-29; run `results/learnability_diagnosis/20261129-100717-D1`; debugging seeds 210-212)
- Script: `benchmarks/learnability_diag.py`. It was run from a scratch copy with the same jobs and then added to the
  repository.
- Food/1k at evaluation. Random: 4.40, 3.94 and 3.66 for seeds 210, 211 and 212.

| lr | seed | 20k | 40k | 60k | 80k | 100k | 100k / random |
|---|---|---|---|---|---|---|---|
| 1e-3 | 210 | 8.26 | 9.60 | 12.82 | 9.54 | 5.98 | 1.36 |
| 1e-3 | 211 | 6.36 | 5.52 | 6.02 | 14.22 | 17.06 | 4.33 |
| 1e-3 | 212 | 5.60 | 7.60 | 12.22 | 12.82 | 12.66 | 3.46 |
| 3e-4 | 210 | 4.94 | 10.22 | 12.16 | 12.98 | 17.70 | 4.02 |
| 3e-4 | 211 | 17.92 | 9.78 | 9.66 | 17.36 | 17.38 | 4.41 |
| 3e-4 | 212 | 5.58 | 8.84 | 9.88 | 13.32 | 26.92 | 7.36 |

- The lr 1e-3 numbers at 100k equal attempt 1's, so runs reproduce.
- DQN does learn in the easy world. On seed 210 with lr 1e-3 it learned and then lost most of it by 100k. The cause was
  not isolated, and no code bug was found.
- lr 3e-4 was picked on these seeds, so this is not validation. Deviation D2 validates it once on 213-215.

## Positive control under D2: PASSED (3/3)
- 2026-11-29, code 1dc428b, run `results/learnability_control/20261129-102232-D2`.
- Fresh seeds 213-215, run once. DQN with R-task, lr 3e-4, 1 update per step, 100 000 steps.

| seed | DQN food/1k | random food/1k | ratio (>= 1.5 needed) | DQN faints/1k | random faints/1k | DQN bumps/1k | smell-reflex food/1k |
|---|---|---|---|---|---|---|---|
| 213 | 14.08 | 4.28 | 3.29 | 0.00 | 0.52 | 0 | 20.02 |
| 214 | 15.74 | 4.24 | 3.71 | 0.06 | 0.60 | 165 | 20.00 |
| 215 | 19.62 | 4.54 | 4.32 | 0.00 | 0.44 | 14 | 19.02 |

- This validates DQN with R-task in the easy world at 100k steps. It does not validate R-abi, LIN, the 20k and 500k
  budgets, or the maze.
- Even here, the hand-written smell-reflex eats at least as much as DQN on 2 of 3 seeds (about 20 vs 14 and 16). On seed
  215, DQN is slightly ahead (19.6 vs 19.0).
- Next, as registered: settings on seeds 200-203.

## Cautious readings (2026-11-29, written while tuning ran; no `results/learnability_test` run existed)
- **Source:** the evolution-track session relayed its summary of a text the owner sent there, after the protocol
  commit (6449c45). The owner did not send this text to this session.
- The registered readings table and the verdict code are unchanged. The test report will put the registered reading
  and this cautious one side by side. The conclusion will go no further than the cautious one.

| registered outcome | cautious reading |
|---|---|
| some R-abi pair learns at 20 000 | Learning is possible with that algorithm, this reward and this world. Something may be missing in ABI's mechanism. It does not show where the gap is |
| only R-task learns at 20 000 | Reward design may affect learning. R-task uses the world's `ate` and `fainted` flags, which ABI does not get, so this is not a fair comparison with ABI |
| learns only at 100 000 or 500 000 | Sample efficiency may be the problem. It does not show that ABI would learn with that many steps |
| no pair learns | Learning was not shown for these algorithms under these test conditions. It does not show that the world cannot be learned |

- ABI is not run on seeds 300-309, so the test makes no direct comparison with ABI.
- After this check, the owner decides whether to continue or archive the ABI maze track. No other experiment is added.
- The evolution-track session has offered to recompute the results table from the raw files before that decision.

## Tuning (2026-11-29, seeds 200-203; code d1c4d18; run `results/learnability_tune/20261129-103013`)
- 68 jobs finished: 16 settings x 4 seeds, plus 4 reference jobs. Every network output checked at a checkpoint is finite.
- `results.json` SHA-256: `33c200663adfaeeaadfb2f57423bd93f9f4d16c12cce4c75fc880506e50bfb23`.
- This table was recomputed from `results.json` separately from the selection code, and the choices match.
- **These are tuning numbers, not evidence:** only 4 seeds, and the settings are chosen on them.
- References (same evaluation): random 3.38 faints/1k (food 0.62), smell-reflex 2.30 (food 1.54).

Mean evaluation faints/1k (food/1k in brackets). **Bold** = chosen:

| learner | reward | setting | 20k | 100k |
|---|---|---|---|---|
| LIN | R-abi | alpha 0.003 | 3.49 (0.27) | 3.26 (0.33) |
| LIN | R-abi | alpha 0.01 | 3.58 (0.32) | 2.85 (0.76) |
| LIN | R-abi | alpha 0.03 | **3.03** (0.37) | 2.72 (0.74) |
| LIN | R-abi | alpha 0.1 | 3.71 (0.18) | **2.64** (1.02) |
| LIN | R-task | alpha 0.003 | 3.34 (0.33) | 3.03 (0.29) |
| LIN | R-task | alpha 0.01 | 3.44 (0.31) | 2.83 (0.66) |
| LIN | R-task | alpha 0.03 | 3.18 (0.45) | 3.03 (0.73) |
| LIN | R-task | alpha 0.1 | **2.90** (0.80) | **2.35** (2.08) |
| DQN | R-abi | lr 3e-4, 0.25 updates | 2.05 (1.40) | 0.91 (2.55) |
| DQN | R-abi | lr 3e-4, 1 update | 1.91 (1.73) | **1.02** (2.50), fixed by D2 |
| DQN | R-abi | lr 1e-3, 0.25 updates | 2.83 (0.70) | 2.50 (1.05) |
| DQN | R-abi | lr 1e-3, 1 update | **1.72** (1.64) | 1.66 (2.12) |
| DQN | R-task | lr 3e-4, 0.25 updates | 3.00 (0.57) | 2.02 (1.93) |
| DQN | R-task | lr 3e-4, 1 update | 3.01 (0.73) | **1.51** (2.32), fixed by D2 |
| DQN | R-task | lr 1e-3, 0.25 updates | 2.67 (1.00) | 1.13 (2.57) |
| DQN | R-task | lr 1e-3, 1 update | **2.19** (1.27) | 2.35 (1.39) |

- Without D2, tuning would have chosen other 100k settings for DQN: lr 3e-4 with 0.25 updates for R-abi (0.91), and
  lr 1e-3 with 0.25 updates for R-task (1.13). D2 was committed before tuning, so it stands.
- Single checkpoints vary a lot. For example, the four seeds of DQN R-abi (lr 1e-3, 1 update) at 100k give 2.62, 0.30,
  0.42 and 3.30.
- The frozen settings are in `benchmarks/learnability_settings.json`.
- Test table: `python -m benchmarks.learnability_table <run>`. It was committed before the test and checked only on
  fake data.

## Test (2026-11-29, seeds 300-309, run once; code 3a196a2; run `results/learnability_test/20261129-113143`)
- 80/80 jobs finished, with no crash and no rerun. 9.4 worker-hours in total.
- Table command: `python -m benchmarks.learnability_table results/learnability_test/20261129-113143`. Its output is
  pasted below unedited.
- The 12 cells were also recomputed with plain Python and no project imports. They agree.

results.json SHA-256 bae61ab6b41d7f31c71b1abf061adc376ec2d93512f1a54aaf1bd21db1790fb4
git commit of the run: 3a196a226705d533840d18838c9e5c17e261b10d 

| learner | reward | steps | faints/1k | ratio to random | better seeds | mean diff [95% CI] | food/1k | learns (all 3 rules) |
|---|---|---|---|---|---|---|---|---|
| LIN | R-abi | 20,000 | 3.15 | 0.96 | 5/10 | -0.13 [-0.55, +0.29] | 0.38 | no |
| LIN | R-abi | 100,000 | 2.99 | 0.91 | 5/10 | -0.29 [-0.97, +0.39] | 0.58 | no |
| LIN | R-abi | 500,000 | 1.12 | 0.34 | 10/10 | -2.17 [-3.02, -1.31] | 2.82 | YES |
| LIN | R-task | 20,000 | 2.50 | 0.76 | 7/10 | -0.79 [-1.50, -0.07] | 1.16 | no |
| LIN | R-task | 100,000 | 2.33 | 0.71 | 8/10 | -0.95 [-1.88, -0.03] | 1.66 | YES |
| LIN | R-task | 500,000 | 1.59 | 0.48 | 9/10 | -1.69 [-2.64, -0.75] | 1.99 | YES |
| DQN | R-abi | 20,000 | 2.05 | 0.62 | 10/10 | -1.23 [-1.75, -0.72] | 1.39 | YES |
| DQN | R-abi | 100,000 | 1.19 | 0.36 | 10/10 | -2.09 [-2.69, -1.49] | 2.23 | YES |
| DQN | R-abi | 500,000 | 0.87 | 0.26 | 10/10 | -2.41 [-3.12, -1.70] | 2.53 | YES |
| DQN | R-task | 20,000 | 1.95 | 0.59 | 10/10 | -1.33 [-1.95, -0.71] | 1.53 | YES |
| DQN | R-task | 100,000 | 1.32 | 0.40 | 10/10 | -1.96 [-2.45, -1.48] | 2.47 | YES |
| DQN | R-task | 500,000 | 1.11 | 0.34 | 10/10 | -2.18 [-2.67, -1.69] | 2.55 | YES |

References, same evaluation:
| agent | faints/1k | ratio | better seeds | food/1k |
|---|---|---|---|---|
| random | 3.28 | 1.00 | - | 0.67 |
| smell-reflex | 2.65 | 0.81 | 7/10 | 1.26 |
| untrained LIN (R-abi) | 4.75 | 1.45 | 0/10 | 0.17 |
| untrained LIN (R-task) | 4.75 | 1.45 | 0/10 | 0.17 |
| untrained DQN (R-abi) | 3.06 | 0.93 | 7/10 | 0.39 |
| untrained DQN (R-task) | 3.06 | 0.93 | 7/10 | 0.39 |

Online, first 20 000 training steps with exploration (descriptive; S20 setting):
| learner | reward | faints/1k | random online | better seeds |
|---|---|---|---|---|
| LIN | R-abi | 3.21 | 3.29 | 6/10 |
| LIN | R-task | 3.09 | 3.29 | 2/10 |
| DQN | R-abi | 2.26 | 3.29 | 8/10 |
| DQN | R-task | 2.71 | 3.29 | 8/10 |

Per seed, faints/1k at evaluation:
| cell | 300 | 301 | 302 | 303 | 304 | 305 | 306 | 307 | 308 | 309 |
|---|---|---|---|---|---|---|---|---|---|---|
| random | 2.70 | 3.14 | 3.34 | 3.38 | 3.20 | 3.46 | 3.60 | 3.62 | 3.16 | 3.22 |
| LIN/abi/20000 | 3.00 | 3.34 | 2.08 | 3.66 | 3.78 | 3.84 | 3.06 | 2.86 | 2.90 | 3.00 |
| LIN/abi/100000 | 3.20 | 3.56 | 2.84 | 1.92 | 3.52 | 1.08 | 3.30 | 3.48 | 3.62 | 3.40 |
| LIN/abi/500000 | 0.08 | 0.10 | 1.22 | 1.76 | 3.10 | 0.10 | 0.32 | 0.12 | 1.76 | 2.60 |
| LIN/task/20000 | 3.62 | 2.82 | 3.66 | 2.10 | 1.58 | 1.26 | 3.64 | 2.18 | 2.46 | 1.64 |
| LIN/task/100000 | 2.64 | 3.96 | 2.12 | 3.34 | 2.38 | 1.16 | 2.74 | 4.06 | 0.50 | 0.38 |
| LIN/task/500000 | 1.40 | 0.08 | 1.56 | 0.06 | 0.46 | 4.32 | 2.12 | 0.86 | 2.68 | 2.36 |
| DQN/abi/20000 | 2.54 | 1.18 | 1.62 | 1.64 | 1.58 | 2.66 | 2.98 | 1.46 | 2.88 | 1.96 |
| DQN/abi/100000 | 2.54 | 0.26 | 0.44 | 1.96 | 0.40 | 0.96 | 1.60 | 1.28 | 0.96 | 1.50 |
| DQN/abi/500000 | 2.32 | 0.20 | 0.36 | 0.96 | 0.14 | 0.10 | 1.64 | 0.08 | 0.94 | 1.94 |
| DQN/task/20000 | 1.98 | 2.56 | 2.12 | 1.76 | 0.62 | 2.08 | 1.14 | 1.48 | 2.98 | 2.80 |
| DQN/task/100000 | 0.16 | 0.68 | 1.44 | 2.44 | 1.18 | 2.30 | 1.24 | 0.90 | 0.66 | 2.18 |
| DQN/task/500000 | 2.10 | 1.24 | 0.88 | 1.06 | 0.88 | 1.06 | 1.94 | 0.40 | 0.78 | 0.72 |

All network outputs finite: True
Passing cells: ['LIN/abi/500000', 'LIN/task/100000', 'LIN/task/500000', 'DQN/abi/20000', 'DQN/abi/100000', 'DQN/abi/500000', 'DQN/task/20000', 'DQN/task/100000', 'DQN/task/500000']
Registered reading: R-abi learns at 20000: the gap is in our brain or rule
verdict.json agrees with this table: True

### Reading
- **Registered reading:** "The senses, ABI's reward and ABI's budget are enough for a standard learner, so the gap is
  in our brain or rule".
- **Cautious reading (recorded before the test; the conclusion goes no further):** learning is possible with that
  algorithm (DQN), this reward and this world. Something may be missing in ABI's mechanism. The test does not show
  where the gap is.
- 9 of 12 cells pass all three rules, so the "only one cell" weakness rule does not apply. The cells are not
  independent: they share mazes and reference lives, and cells with the same learner, reward and setting are
  checkpoints of one training life.
- **Not passing:** LIN R-abi at 20k and 100k, and LIN R-task at 20k. That last one just misses: 7/10 seeds, and a ratio of
  0.761 where 0.75 is allowed.
- LIN R-task at 100k passes narrowly: 8/10 seeds, CI upper end -0.03, ratio 0.71.
- **What this says about earlier explanations:**
  - "This maze cannot be learned from these senses" is refuted under these test conditions, including by a linear
    learner at 500k.
  - "About 12 food events per 20k steps are too few for any learner" is not supported. DQN passes at 20k, but it
    replays its experience (about 19 000 updates of 64 samples).
  - "ABI's reward signal cannot guide learning" is not supported either. DQN passes with exactly this signal (before
    ABI's running baseline).
- **Limits:**
  - ABI was not run on these seeds, so nothing here compares ABI directly. ABI was also scored online while learning;
    the online rows above are descriptive.
  - DQN uses backprop, replay and a hidden layer, none of which ABI's rules allow. The test does not show which of
    these matters, and LIN differs from DQN in several ways at once. LIN is not a stand-in for ABI.
  - Each learner is trained and evaluated in the same maze. Generalisation was not tested.
  - There is one training life per seed. Single checkpoints are noisy, and some seeds get worse with more steps (LIN
    R-task, seed 305: 1.16 at 100k, 4.32 at 500k).
  - Better average faints do not mean more food on every seed: DQN R-abi at 20k eats more than random on 7/10.
- As decided, no new tuning or experiment follows from this result here. The owner decides whether to continue or
  archive the ABI maze track.

## Post-test correction (2026-11-29, written after the results were known)
The numbers, pass/fail results, registered reading, protocol and code are unchanged. Where this section and the earlier
text disagree, this section is correct.

**Independent recheck.** The evolution-track session recomputed all 12 cells from `results.json` (the SHA-256 matches)
with its own code. All cells match, and so do the reference and online rows.
- The check was **not fully blind**. While looking at the git log, it saw the title of fcf2f69, which gives "9/12" and
  the DQN R-abi 20k result. It computed every cell before opening the table, this reading or `verdict.json`.

**Caveat it found, confirmed here in the code: R-abi learners also get the world's `fainted` flag.**
- `benchmarks/learnability.py:116` passes `info["fainted"]` to the learner for **both** rewards.
  - DQN uses it to cut the n-step return and the bootstrap.
  - LIN uses it to drop the bootstrap and reset its traces.
- In R-abi, the reward and the policy input come only from the observation. **The learning target does not.** ABI gets
  no such flag: `abi/expand.py` reads it only for logging.
- When the estimated future value is positive, cutting it at a faint acts as an extra cost for fainting, on top of
  R-abi. **The size of this effect is unknown.** The flag may be inferable from the jump in energy and pain, but that
  was not tested.
- "A faint ends the return" was registered, so this is not a deviation and no cell changes. But the protocol says R-task
  uses the flags "for the reward only", and it calls them privileged only for R-task. The cautious table also names only
  R-task. All of these miss the flag's use in the learning target. I wrote this design and missed it. The other
  session's earlier review missed it too.

**Wording corrections:**
1. "DQN passes with exactly this signal": **the reward is the same, but the learning target also uses the `fainted`
   flag.** This limit applies to all four passing R-abi cells, including LIN at 500k.
2. "'ABI's reward signal cannot guide learning' is not supported" holds only for R-abi **plus** that flag.
3. The registered reading ("ABI's reward ... enough", "the gap is in our brain or rule") stays verbatim, but **the
   result does not establish either part**. It does not show that R-abi alone is enough, or where the gap is.
4. "This maze cannot be learned from these senses is refuted" should say: **learning was shown with these
   observations as policy input, plus the faint flag during training.** Evaluation uses frozen weights and no flag.
5. The docstring in `baselines/standard_learners.py` ("exactly ABI's observation ... and nothing else") is true only of
   the policy input. The run's code is left unchanged on purpose, so this is where it is corrected.
6. The title of fcf2f69 ("DQN with ABI's reward passes") has the same limit as point 1.

No rerun without the flag is planned: the owner decided that no new experiment follows this test.
