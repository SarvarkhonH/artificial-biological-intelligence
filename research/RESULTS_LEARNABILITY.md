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
