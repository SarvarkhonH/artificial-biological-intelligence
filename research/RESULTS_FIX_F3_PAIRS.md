# Results — fix bench F3, pair B+A
Protocol: `research/PROTOCOL_FIX_F3_PAIRS.md` (0822aa2). Code: `abi/fix_pairs.py` + `tests/test_fix_pairs.py`
(245b01b; 12 tests pass together with tests/test_fix_f3.py).

## Run registry
| run | seeds | commit | log | deciding |
|---|---|---|---|---|
| `results/abi_fix_pairs/20261126-161025` | 100, 101 (n = 8 only) | 245b01b | `check_100-101.log` | no (code check) |
| `results/abi_fix_pairs/20261126-161437` | 0-9, BA/F3_n8 + BA/F3_n0 | 245b01b | `eval_0-9.log` | **yes — the one measurement** |

    python -m abi.fix_pairs --seeds 0 1 2 3 4 5 6 7 8 9 --eval

## Verdict (`correct` >= 0.80 on >= 8/10 seeds, arm `external`)
| condition | learn mean | seeds >= 0.80 | min seed | reversal mean | reversal >= 0.80 |
|---|---|---|---|---|---|
| bridge, no mechanism, F3_n8 | 0.60 | 1/10 | — | — | — |
| B alone, F3_n8 (`RESULTS_FIX_F3.md`) | 0.75 | 5/10 | 0.51 | 0.76 | 6/10 |
| A alone, F3_n8 | 0.77 | 4/10 | 0.63 | 0.77 | 3/10 |
| **B+A, F3_n8** | **0.98** | **10/10** | 0.94 | 0.98 | 10/10 |
| **B+A, F3_n0** | **0.99** | **10/10** | 0.97 | 0.99 | 10/10 |

**B+A FIXES n = 8** (n8 LEARNED and n0 still LEARNED). Every one of the 20 lives ends with each cue strong onto its
correct pool and ~0 onto the other (e.g. seed 0: A [3.99, 0.00], B [0.00, 3.93]); neither failure mode of the
single mechanisms (B: a collapsed cue near 0 on both pools; A: growth on both pools) appears. Reversal, which
does not decide, is also 10/10.

Reading (not shown by this run): consistent with the pre-registered hypothesis that the two single-mechanism
failures are complementary - B gives selection, A lifts a collapsed cue back into play. An ablation that would
show it directly (which synapses A raises in a B-collapse life) has not been run.

## Follow-up as registered: n = 32 and n = 128
Run `results/abi_fix_pairs/20261126-165956`, commit cd0a1a6, log `eval_next_0-9.log`, seeds 0-9, one run:

    python -m abi.fix_pairs --seeds 0 1 2 3 4 5 6 7 8 9 --eval --next

| condition | bridge brain (no mechanism) | B+A learn mean | seeds >= 0.80 | min seed | reversal >= 0.80 |
|---|---|---|---|---|---|
| F3_n32 | 0/10 | 0.99 | **10/10** | 0.96 | 10/10 |
| F3_n128 | 0/10 | 0.97 | **10/10** | 0.91 | 10/10 |

**B+A FIXES n = 128** (all 128 built noise channels in use, ~64 lit per trial). End weights stay selective
(cue -> wrong pool <= 0.03 on every seed); the winning weights are a bit lower at n = 128 (2.3-3.5 vs ~4), as
expected with A holding each neuron's sum fixed while more channels share it.

## Limitation found after the run: A needs a reservoir of other inputs
Found by the bridge session (code check, seeds 100-101, `fix_pairs.Brain(n_extra=0)`, not deciding): with NO
built extra channels, B+A does NOT learn the base task (learn 0.50, 0.63; cue weights ~[[0.10, 0.00],
[0.00, 0.11]]); the bridge brain gets 0.99 there. The arithmetic, checked here at seed 100:

| built channels | inputs per motor neuron | birth sum (mean) | max mean weight if one cue (40 synapses) takes it all |
|---|---|---|---|
| 0 | 80 | 4.02 | 0.10 |
| 128 | 5200 | 260.21 | 4.0 (w_max; the sum would allow 6.5) |

A holds each motor neuron's input sum at its birth value, so a cue can only grow by taking weight from the
neuron's other inputs. Every F3 level here (including `F3_n0`, which has 128 *silent* built channels) has that
reservoir; the operant base brain does not. So "n0 10/10" above means "no lit noise", not "the base brain".
For the maze (297 channels) a reservoir exists, but whether the cap binds depends on how many inputs per motor
neuron must be strong at once; the maze protocol must state this and check it.

## What this does and does not show
- Shown: on the bridge task, the B+A brain learns and reverses with up to 128 extra random channels, where the
  same brain without them learned 0/10. Lives are 30 in total at n >= 8, all at criterion.
- Not shown: the noise here is uncorrelated with reward; maze inputs are structured and partly predictive.
  Rare reward (F1), delayed reward (F2a; a separate bench), five actions together with crowding, and the maze
  itself are untested with B+A.
- Next, as registered: B+A to the maze as a new pre-registered deviation of `PROTOCOL_RUNG1_WORLD.md`.
