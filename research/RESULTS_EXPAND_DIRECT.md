# Results — expansion layer + direct pathway, one B+A over both
Protocol `research/PROTOCOL_EXPAND_DIRECT.md` (72db1ba); code `abi/expand.py` `direct=True` + tests (ae0a0fe,
6 tests pass). Tuning seeds 100-109 only; evaluation seeds 0-9 not run. Nothing tuned (HConfig frozen at fd41565).

## Step 1 — bridge base task, no built extra channels
`python -m abi.expand --seeds 100 ... 109 --conds base --arms external off --workers 1 --direct --tag direct-step1-base`
(`results/abi_expand/20261127-143021-direct-step1-base`, `direct_step1_base.log`)
- external: learn mean **0.98**, >= 0.80 on **10/10** (.99 .97 .99 .98 .99 1.00 .98 .97 1.00 .97)
- off: mean 0.50, 0/10 (max 0.54).
- End: direct cue weights A [~2.7, 0.00], B [0.00, ~2.7]; H -> motor weights 0.00 (94-98% at 0); direct share
  of each motor neuron's sum 1.00.

## Step 2 — bridge F3 n = 128
`python -m abi.expand --seeds 100 ... 109 --conds F3_n128 --arms external --workers 1 --direct --tag direct-step2-n128`
(`results/abi_expand/20261127-150612-direct-step2-n128`, `direct_step2_n128.log`)
- external: learn mean **0.94**, >= 0.80 on **10/10** (.95 .98 .89 .93 .96 .95 .94 .97 .99 .82); reversal 0.85-0.98.
- End: direct cue weights ~3.5-4.0 onto the correct pool, <= 0.01 onto the wrong one; direct share 0.92-1.00.

## Comparison (all bridge, B+A)
| brain | base | F3 n128 |
|---|---|---|
| direct only | fails (0.50, 0.63; seeds 100-101) | 10/10 (seeds 0-9) |
| H only | 10/10, 0.89 | 0/3 |
| **direct + H, one A** | **10/10, 0.98** | **10/10, 0.94** |

## Reading (as registered: "1 and 2 pass: the two pathways are complementary")
Both steps pass. But the mechanism is narrower than "two complementary representations": on both tasks H's
weights onto motor go to 0 and the direct pathway carries everything. H acts as a weight reservoir for A, not as
a code. In the maze a reservoir already existed (D3: 648 inputs per motor neuron) and B+A still did not steer, so
this result does not predict a maze pass. Next as registered: step 3 (maze, tuning seeds), only on the owner's yes.
