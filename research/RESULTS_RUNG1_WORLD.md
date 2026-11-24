# Results — Rung 1 in the world

Protocol: `research/PROTOCOL_RUNG1_WORLD.md` (committed first, `f7d2b97`). Frozen baseline: tag `baseline-2026-11-24`.
Every run on evaluation seeds 0–9 is listed here. Numbers are mean ± 95% CI over the 10 seeds, as written by
`benchmarks/run.py` into `results/benchmarks/<agent>/<run>/summary.json`.

## Run registry
| date | arm | command | git commit | run directory |
|---|---|---|---|---|
| 2026-11-24 | A5 random | `python -m benchmarks.run --agent random --tests 1 --seeds 10 --workers 2` | f7d2b97 | `results/benchmarks/random/20261124-225713` |
| 2026-11-24 | A4 smell | `python -m benchmarks.run --agent smell --tests 1 --seeds 10 --workers 2` | f7d2b97 | `results/benchmarks/smell/20261124-225739` |
| 2026-11-24 | A6 oracle | `python -m benchmarks.run --agent oracle --tests 1 --seeds 10 --workers 2` | f7d2b97 | `results/benchmarks/oracle/20261124-225804` |

No ABI arm (A1–A3) has been run yet: the ABI agent does not exist.

## Reference arms — benchmark #1 survival, full mode (20 000 steps per window)
| arm | faints / 1k, smell on (primary) | food / 1k, smell on | faints / 1k, smell off | food / 1k, smell off | repository pass (<= 0.10 x random) |
|---|---|---|---|---|---|
| A5 random | 3.32 ± 0.13 | 0.59 ± 0.11 | 3.49 ± 0.27 | 0.57 ± 0.23 | 0/10 |
| A4 smell reflex | 2.38 ± 0.56 | 1.43 ± 0.44 | 3.24 ± 0.59 | 0.85 ± 0.47 | 0/10 |
| A6 oracle | 0.01 ± 0.01 | 8.34 ± 1.27 | 0.01 ± 0.02 | 6.63 ± 1.62 | 10/10 |

Per seed, faints / 1k with smell on (seeds 0–9):
- random: 3.30, 3.20, 2.95, 3.55, 3.55, 3.30, 3.15, 3.45, 3.35, 3.40
- smell:  2.85, 2.90, 2.70, 3.10, 1.15, 1.85, 3.10, 1.10, 2.95, 2.15
- oracle: 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.05, 0.00, 0.00

## What these numbers set up
- The task is solvable (oracle: almost no faints) and not trivial (random: 3.3 faints per 1 000 steps).
- The hand-coded reflex is only about 28% better than random with smell and about 7% without, and it varies a lot
  between layouts (1.10 to 3.10). So criterion S2 ("beat the reflex on >= 8/10 seeds") asks for a real but
  modest gain; the repository pass rule (>= 90% fewer faints than random) is far beyond it.
- Target for arm A3 (frozen ABI): it must sit near 3.3, like random. Clearly lower means the wiring hides a reflex.

## ABI arms
(not run yet)
