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
