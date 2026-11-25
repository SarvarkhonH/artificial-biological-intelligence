# Results — operant conditioning bench

Protocol: `research/PROTOCOL_OPERANT.md` (committed first, `8acc2ce`, before the code existed).
Code and frozen configuration: `abi/operant.py`, `tests/test_operant.py` (commit `17b847e`, before any run on
seeds 0-9). Deviations from the protocol: none.

## Run registry — every run on evaluation seeds 0-9
| date | command | git commit | run directory |
|---|---|---|---|
| 2026-11-25 | `python -m abi.operant --seeds 0 1 2 3 4 5 6 7 8 9 --eval` | 17b847e | `results/abi_operant/20261125-120404-eval` |
| 2026-11-25 | `python -m abi.operant --seeds 0 1 2 3 4 5 6 7 8 9 --eval --no-inhibition --arms on external` | 17b847e | `results/abi_operant/20261125-120502-eval-noinh` |

Each was run once. A life (1 400 trials, 490 s of brain time, 130 neurons) takes 3-5 s.

## Result on seeds 0-9 (frozen configuration)
`correct` = fraction of rewarded choices in the last 50 trials of a phase; mean [min-max] over the 10 seeds.

| arm | acq_A | acq_B | both | reversal | seeds passing all four phases (>= 0.80) |
|---|---|---|---|---|---|
| `on` (interoceptive dopamine) | 0.94 [0.88-0.98] | 0.99 [0.96-1.00] | 0.97 [0.92-1.00] | 0.98 [0.92-1.00] | **10/10** |
| `off` (plasticity off) | 0.51 [0.40-0.60] | 0.52 [0.38-0.64] | 0.49 [0.40-0.58] | 0.50 [0.34-0.64] | 0/10 |
| `random` (coin) | 0.53 [0.40-0.64] | 0.55 [0.48-0.62] | 0.46 [0.40-0.52] | 0.52 [0.46-0.68] | 0/10 |
| `external` (fixed pulse) | 0.95 [0.88-1.00] | 0.99 [0.96-1.00] | 0.98 [0.94-1.00] | 0.97 [0.88-1.00] | 10/10 |

Criteria fixed in advance:
- **C1 learns: met** (`on` 10/10, needed >= 8).
- **C2 adapts: met** (`reversal` >= 0.80 on 10/10). Mean curve of `on` after the rule is reversed, in blocks of 50
  trials: 0.26, 0.76, 0.88, 0.93, 0.93, 0.96, ... 0.98 - below chance at first (the old habit), above 0.80 from
  the third block.
- **C3 learning is the cause: met** (`off` 0/10, `random` 0/10, allowed <= 1).
- **C4:** `external` and `on` both pass, so neither the reward signal nor the interoceptive pathway is the fault.

Named outcome: "the brain changes its action through reward, including after the rule is reversed".

Energy bill per life (mean over seeds): `on` 386 050 spikes, 10.9 M synaptic events, 6.06 Hz per neuron;
`off` 290 804 spikes, 10.1 M synaptic events, 4.57 Hz.

### Control required by world deviation D1: lateral inhibition removed (same seeds, same configuration)
| arm | acq_A | acq_B | both | reversal | seeds passing all four |
|---|---|---|---|---|---|
| `on`, no inhibition | 8/10 at criterion | 10/10 | 10/10 | 8/10 | 7/10 |
| `external`, no inhibition | 9/10 | 10/10 | 10/10 | 9/10 | 8/10 |

Inhibition is not required for learning here, but it makes it more reliable (10/10 against 7-8/10).

## What this does and does not show
- It reproduces a textbook effect (instrumental conditioning with reversal) that reward-modulated STDP models
  showed in the 2000s-2010s. Nothing here is a new finding.
- `on` and `external` are almost the same experiment in this bench: the body is kept food-restricted
  (energy ends every phase at about 0.03), so hunger is always near 1 and the interoceptive burst is nearly
  constant (about 0.12 against the fixed 0.10). The hunger scaling itself is NOT tested here.
- The task is the easiest possible: 2 cues with separate neurons, 2 actions, reward right after the choice,
  about half of the first choices rewarded. The maze has 297 input channels, 5 actions and about 12 meals in
  20 000 steps.

## Tuning log (seeds 100-109 only)
All runs: `python -m abi.operant --seeds ... --set ...` in `results/abi_operant/*-tune*`.

| setting (changes from the row above) | arm, seeds | passing all four | what happened |
|---|---|---|---|
| standard Izhikevich 2007 constants (a_minus 0.15, tau_c 1 s, tonic 0.002, no baseline, pulse 0.5) | all, 100-101 | 0/2 | chance in every phase |
| a_minus 0, tonic 0, tau_c 200 ms, pulse 0.1, baseline over 20 trials | external, 100-103 | 4/4 | learns all phases |
| same, baseline removed | external, 100-103 | 0/4 | every weight at w_max, chance |
| same with baseline, a_minus 0.15 | external, 100-103 | 0/4 | ANTI-learning: 0.00-0.10 correct in phases 1-3 |
| baseline + a_minus 0, lateral inhibition w_inh 3 | external, 100-103 | 4/4 | learns, 0.92-1.00 |
| `on`, body food 0.04 / cost 0.02, da_food 5 | on, 100-103 | 0/4 | 0.46-0.76; body sated (energy 0.9-1.0), bursts vanish |
| `on`, same, inhibition | on, 100-103 | 0/4 | 0.54-0.88 |
| `on`, body food 0.03 / cost 0.03 (food-restricted), da_food 4 | on, 100-103 | 3/4 | 0.76-1.00 |
| `on`, same, inhibition  **(frozen)** | on, 100-103 | 4/4 | 0.92-1.00 |
| `on`, same, da_food 8, no inhibition | on, 100-103 | 3/4 | 0.78-1.00 |
| frozen configuration | all, 100-109 | on 10/10, external 10/10, off 0/10, random 0/10 | |
| frozen, inhibition removed | on + external, 100-109 | on 8/10, external 10/10 | |

## What the tuning log says about the failure in the maze (to be tested there, not yet shown)
1. **The reward baseline is necessary.** Without "reward minus its running average" every weight saturates and
   the choice stays at chance - the same end state as rows 2-5 of the maze tuning log.
2. **The standard LTD-dominant STDP window learns the wrong way round** with rate-coded input that stays on
   during the choice: the eligibility of "cue active, action taken" is negative, so reward weakens exactly the
   pathway that was used. All maze runs with a_minus = 0.15 had this problem.
3. **A sated body stops learning.** Expected (and the Pavlov bench shows the same), but it means the body
   parameters decide whether the interoceptive arm can learn at all.
4. Lateral inhibition helps reliability but is not the missing piece.
The maze agent (`abi/agent.py`) has no reward baseline yet. Points 1 and 2 are the first things to carry over.
