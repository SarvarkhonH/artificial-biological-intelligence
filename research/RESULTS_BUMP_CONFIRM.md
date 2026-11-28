# Results: PROTOCOL_BUMP_CONFIRM.md (4099a14)
- Run `results/bump_confirm/20261128-154131-eval`, git 4099a14; evaluation seeds 0-9, both arms, exactly once.
- Exit code 0, no crash, no rerun. Command: `python -m benchmarks.bump_confirm`.

## Verdict (computed by the registered code, `verdict.json`)
**Confirmed: the system lowers bumps, partly by bumping less per forward move.** Both the primary and the secondary
measure pass, but the per-forward part is small (see "Size of each part").

| measure (window on) | learn < frozen | mean paired diff | 95% t-interval (df 9) | sign-test p (descr.) | passes |
|---|---|---|---|---|---|
| **bumps/1k (primary)** | **10/10** | **-26.4** | **[-37.9, -14.9]** | 0.002 | yes (8/10 and upper < 0) |
| bumps per forward action (secondary) | 8/10 | -0.018 | [-0.031, -0.006] | 0.109 | yes (8/10 and upper < 0) |
| bumps/1k, window off (descr.) | 10/10 | -32.1 | [-41.4, -22.8] | 0.002 | - |

The two readings, kept separate:
- **Direction across seeds (8/10 rule):**
  - primary 10/10;
  - secondary exactly at the 8/10 threshold.
- **Mean size (t-interval):**
  - primary clearly away from 0;
  - secondary only just below 0 (upper end -0.006).

## Per seed (window on)
| seed | bumps/1k learn | frozen | per-forward learn | frozen | forward share learn | frozen |
|---|---|---|---|---|---|---|
| 0 | 129.9 | 146.2 | 0.720 | 0.727 | 0.180 | 0.201 |
| 1 | 111.4 | 147.9 | 0.715 | 0.740 | 0.156 | 0.200 |
| 2 | 120.0 | 145.3 | 0.724 | 0.722 | 0.166 | 0.201 |
| 3 | 103.3 | 150.8 | 0.729 | 0.749 | 0.142 | 0.201 |
| 4 | 127.8 | 147.0 | 0.727 | 0.739 | 0.176 | 0.199 |
| 5 | 116.3 | 149.3 | 0.718 | 0.760 | 0.162 | 0.196 |
| 6 | 97.6 | 151.9 | 0.708 | 0.753 | 0.138 | 0.202 |
| 7 | 140.3 | 147.9 | 0.728 | 0.744 | 0.193 | 0.199 |
| 8 | 137.1 | 146.2 | 0.747 | 0.736 | 0.183 | 0.199 |
| 9 | 136.5 | 151.7 | 0.730 | 0.756 | 0.187 | 0.201 |

## Size of each part (descriptive, added in this report)
- Since bumps = forward moves x bumps per forward move, the drop splits into two parts (arm means, log scale):
  - forward share 0.200 → 0.168 (ln ratio -0.174);
  - bumps per forward 0.743 → 0.725 (ln ratio -0.025).
- So about **88% of the drop comes from moving forward less**, and about 12% from bumping less per forward move.
- This repeats the tuning-seed picture.

## What did not change (descriptive, as in every earlier maze test)
- faints/1k, learn vs frozen: lower on 4/10 seeds, tie on 2, higher on 4. Arm means are 3.23 vs 3.25.
- food/1k: arm means 0.62 vs 0.66.
- So fewer bumps do not help survival in this world.

## Reading
- The first ABI result that repeats on independent evaluation seeds under a pre-registered rule.
- In words: in the C0 maze, the dopamine-gated STDP agent makes about 18% fewer wall bumps than its frozen twin.
  - Mostly, it moves forward less.
  - Slightly, its forward moves bump less often.
- It is **not** evidence of general learning from pain, of navigation or foraging, or of consciousness.
- No code, parameter or criterion was changed after the run.
