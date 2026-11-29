# Results: learned dopamine critic (PROTOCOL_CRITIC.md)

**Late report.** The run is from 2026-11-26. No report was committed then. These numbers were recounted from the
saved file for the open record. **Nothing was run again.**

- Measurement: `raw_results/exp-critic/abi_critic/20261126-211513-measure/results.json` (code 423b158, 88 lives).
- Seeds 102-109, as registered. Tuning used seeds 100-101. Seeds 0-9 were not used.
- Tuning chose kappa = 1, eta = 0.02.
- A seed passes when `correct` (last 100 trials of `learn`) is >= 0.80. LEARNED needs >= 7/8 seeds.

| condition | critic (`CR`) | B+A only (`BA`) | mean `correct`, CR / BA |
|---|---|---|---|
| `j0`, no delay | 8/8 | 8/8 | 0.985 / 0.990 |
| `j2`, 700 ms delay | **7/8** | 3/8 | 0.958 / 0.672 |
| `j5`, 1 750 ms delay | 5/8 | 2/8 | 0.877 / 0.646 |
| `p0.2`, 20% reward | 4/8 | **8/8** | 0.824 / 0.896 |
| `p0.05`, 5% reward | 3/8 | 2/8 | 0.761 / 0.738 |

Plasticity off (`j0`): 0/8, mean 0.508.

## Verdict by the registered rules
- **Valid:** `off` passes on 0/8 (<= 1 allowed), and `CR/j0` is LEARNED.
- **Delayed reward: clear improvement.** The critic passes on 4 more seeds at `j2` and 3 more at `j5`, and is not
  worse at either level. `j5` is not LEARNED (5/8).
- **Rare reward: no clear improvement.** The critic is worse at `p0.2` (4/8 against 8/8).
- Step 2 needed both factors to improve, so it was not run. Under the protocol, this form is **not carried forward**.

## Limits
- 8 tuning-range seeds, one task, no independent confirmation. **The critic was never tested in the maze.**
- The critic is a 2x2 rate-level table, not spiking neurons.
