# Results — sparse expansion layer (protocol `research/PROTOCOL_EXPAND.md`, 0971402; code fd41565)
Tuning seeds only (100-109); evaluation seeds 0-9 not run. Brain: 2000 RS hidden cells, fixed fan-in 8 random
sensory channels (w_in 1.9), 10 FS feedback-inhibition cells, plastic H -> motor with B+A; ~5% of H active.

## Step 1 — bridge base task, no extra channels (where B+A alone failed)
`python -m abi.expand --seeds 100 ... 109 --conds base --arms external off --workers 1 --tag step1-base`
(`results/abi_expand/20261126-211523-step1-base`, `step1_base.log`)
- external: learn mean 0.89, >= 0.80 on **10/10** (0.92 .84 .89 .89 .85 .90 .85 .92 .92 .95)
- off: mean 0.50, 0/10. End weights selective (cue A [0.42, 0.00], cue B [0.00, 0.41]).

## Step 2 — bridge F3 n = 128 noise channels
`python -m abi.expand --seeds 100 ... --conds F3_n128 --arms external --workers 1 --tag step2-n128`
(`results/abi_expand/20261126-220606-step2-n128`; the run died overnight after 2 seeds, seed 102 rerun
unchanged at fd41565 as `20261127-092818-step2-n128-seed102`)
- seed 100 0.45, seed 101 0.56, seed 102 0.50: **0/3**, at chance. Stopped (registered: stop early when a step
  clearly fails); seeds 103-109 not run.
- Why (from the run): `cells [0, 0]` - no H cell is dominated by a cue. With 130 channels and fan-in 8, a cell
  samples a cue channel rarely, and when it does the other ~7 inputs are noise channels that are lit half the
  time, so the cell's firing carries almost no cue information.

## Reading
The expansion layer fixes the reservoir failure of B+A (base 10/10) but not crowded input (n128 0/3). B+A has
the opposite profile (n128 10/10, base fails). Neither alone is enough; this is recorded, no mechanism is added.
