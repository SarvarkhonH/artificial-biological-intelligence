# Results: maze signal conditions C0-C7 (protocol `PROTOCOL_MAZE_SIGNAL.md`, 9d0cadb + deviation D1)

- Runner code: 510c467 (switches, probes, D1 fix). Report script: 0651ad4 (it only skips INVALID runs).
- Seeds: tuning seeds 100-109 only. **This is not an evaluation.** Seeds 0-9 were not run.
- Each condition: 10 seeds x 2 arms (`exd_intero` learning, `exd_frozen`), 20 000 steps, window "on".
- Runs are in `results/maze_signal/`:
  - C0: `20261127-190722-C0`. It reproduced step 3 with 0 mismatches (checked again before C2 started).
  - C2: `20261127-205615-C2`
  - C4: `20261127-221809-C4`
  - C5: `20261127-233355-C5`
  - C3: `20261128-005200-C3`
  - C6: `20261128-021218-C6`
  - C1: `20261128-033326-C1`
  - C7: `20261128-045628-C7`
- `INVALID-D1-20261127-202907-C2` is not used.
- No crashes. Nothing was rerun or stopped early.

## 1. Registered criteria (from `python -m benchmarks.maze_signal_report`)

- **learns** = learning arm has fewer faints than frozen on >= 7/10 seeds AND the mean difference is < 0.
- **better than C0** = the (learning - frozen) difference is smaller than in C0, paired by seed, on >= 7/10 seeds.
- **L** = L < 0 on >= 7/10 seeds.
- **E** = E > 0 on >= 7/10 seeds.
- The frozen mean is >= 0.5 in every condition, so the food fallback is never used.

| cond | change | learns | fewer faints than frozen | mean diff | L<0 | E>0 | N better | better than C0 | frozen faints/1k |
|---|---|---|---|---|---|---|---|---|---|
| C0 | none | **no** | 4/10 | -0.04 | **7/10** | **7/10** | 4/10 | - | 3.34 |
| C1 | world bump pain 0 | **no** | 3/10 | -0.02 | 6/10 | 4/10 | 3/10 | 4/10 | 3.27 |
| C2 | bump dip off | **no** | 5/10 | -0.08 | 6/10 | 3/10 | 6/10 | **7/10** | 3.34 |
| C3 | food 3 -> 12 | **no** | 5/10 | -0.10 | **8/10** | **7/10** | 4/10 | 6/10 | 1.80 |
| C4 | da_pain 0 | **no** | 6/10 | -0.02 | 5/10 | 4/10 | 5/10 | **8/10** | 3.34 |
| C5 | da_food 0 | **no** | 4/10 | -0.08 | **7/10** | 1/10 | 5/10 | **7/10** | 3.34 |
| C6 | tau_c 2000 | **no** | 6/10 | -0.07 | **7/10** | 5/10 | 6/10 | 5/10 | 3.34 |
| C7 | C3 + C6 | **no** | 6/10 | -0.12 | **7/10** | **8/10** | 2/10 | **7/10** | 1.80 |

**No condition learns.** The best result is 6/10, in C4, C6 and C7.

## 2. Predictions against the pre-registered refutation conditions

| cause | refuted if | measured | verdict |
|---|---|---|---|
| P (punishment imbalance) | C2 and C4 both not better than C0 | C2 7/10, C4 8/10 | **Not refuted.** But the rest of P's prediction fails. C5 was predicted not to be better, and it is (7/10). C1 was predicted to behave like C2; C1 is 4/10 and C2 is 7/10. Neither C2 nor C4 learns. |
| P via sensing | C1 not better than C0 | C1 4/10 | **Refuted** |
| S (reward sparsity) | C3 not better than C0 | C3 6/10 | **Refuted.** E in C3 is 7/10, the same as C0. |
| D (delayed credit) | E not > 0 in C0, or C6 not better than C0 | E in C0 7/10, N better 4/10, C6 5/10 | **Refuted** (C6 is not better) |
| none | - | 4 conditions are "better than C0", none learns | see 3 |

Registered readings that apply:

- **C5 is better than C0 on 7/10 and learns as well as C0** (4/10 for both). The registered reading: *the food signal contributes nothing measurable to survival in C0; behaviour is set by pain alone.*
- **C7 does not learn, and neither do C3 or C6.** So no D x S interaction is shown.

## 3. Why "better than C0" is not specific here (post-hoc; descriptive only, no new criterion)

- In C0, C2, C4, C5 and C6 the frozen arm is **bit-identical** to C0's frozen arm (checked, 10/10 seeds). The same holds for C3 against C7.
- So in those conditions, "better than C0" only compares two learning lives on the same seed. One is C0's; the other is the condition's.
- Mean learning-arm faints/1k:

| C0 | C2 | C4 | C5 | C6 |
|---|---|---|---|---|
| 3.30 | 3.26 | 3.33 | 3.27 | 3.27 |

- C0 contains one outlier, seed 109 at 2.10. Without it, C0's learning arm is about 3.43.
- Two opposite removals are both "better than C0": removing punishment (C4, 8/10) and removing reward (C5, 7/10). So this score mostly measures how two noisy learning lives differ, not the effect of one factor.
- I read it as noise around C0, not evidence for P.

## 4. What the rule does learn (registered metric 3, wall collisions; descriptive)

| cond | bump dip present? | bumps learn < frozen | mean bumps/1k learn / frozen | faints learn / frozen | food learn / frozen |
|---|---|---|---|---|---|
| C0 | yes | **10/10** | 124 / 151 | 3.30 / 3.34 | 0.59 / 0.58 |
| C3 | yes | **10/10** | 122 / 151 | 1.70 / 1.79 | 2.02 / 2.04 |
| C5 | yes | **10/10** | 128 / 151 | 3.27 / 3.34 | 0.60 / 0.58 |
| C6 | yes | **10/10** | 126 / 151 | 3.27 / 3.34 | 0.61 / 0.58 |
| C7 | yes | **10/10** | 119 / 151 | 1.68 / 1.79 | 2.06 / 2.04 |
| C1 | no (world) | 4/10 | 150 / 150 | 3.25 / 3.26 | 0.65 / 0.63 |
| C2 | no (agent) | 8/10 (tiny) | 150 / 151 | 3.26 / 3.34 | 0.62 / 0.58 |
| C4 | no (all pain) | 3/10 | 161 / 151 | 3.33 / 3.34 | 0.60 / 0.58 |

- Bump avoidance is learned in every condition that has the bump dip: 10/10 seeds, about 25 fewer bumps per 1k. It vanishes in every condition without the dip.
- This shows the dopamine-STDP loop **does** learn from the punishment it receives.
- But fewer bumps do not reduce faints. Bumps cost no energy, and faints come from hunger and hazards.
- Food intake of the learning arm equals the frozen arm in all 8 conditions, including 4x more food (C3) and a 10x longer trace (C6).
- So: the rule learns what it is punished for. In this world, that is not what keeps the agent alive.

## 5. The three C2 checks requested by the owner

1. **The bump dip is off in a real C2 life.**
   - C2's `raw_da` has **no `bump` source** on any of the 10 seeds: 0 events, 0.0 value.
   - C0 has 2081-2814 bump dips per window (-104 to -141).
   - The test `test_c2_gate_fires_in_a_real_life` passes.
2. **Bumps still reach the senses and the motor system.**
   - `world_config("C2") == world_config("C0")` is True.
   - In a C2 world a bump gives touch 1.0 and pain 0.10000000149 in the observation.
   - C2 learning arms still bump 144-160 per 1k.
   - The frozen arm is bit-identical to C0, so the world and the sensing are unchanged.
3. **The other signals are kept.** Per window on, C2 vs C0, all seeds:
   - **food bursts:** 8-16 events (+2.4 to +4.4) vs 6-34 (+1.6 to +6.4);
   - **faint dips:** 61-70 (-30.5 to -35.0) vs 42-71;
   - **faint wake bursts:** 61-70 vs 42-71;
   - **hazard dips:** 30-215 (-15 to -108) vs 48-234.
   - All are present. Event counts differ only because behaviour differs.

## 6. Observation for the owner's choice (post-hoc, NOT tested, NOT a hypothesis of this protocol)

- The +0.3 energy burst on waking from a faint passes through the same `da_food x gain x (1 - prev)` rule.
- In C0 it delivers **+12.5 to +21.2 raw dopamine per window**. Food delivers **+1.6 to +6.4**.
- CORRECTION (2026-11-28, after re-reading `abi/agent.py` `_dopamine`): the burst and the faint dip are computed in
  the SAME call, in the same step, and summed. It is not a separate reward. Energy before waking is about 0, so the
  burst is about +0.3 and the net signal of one faint is about -0.5 + 0.3 = -0.2.
- So the real effect is that fainting, the event that ends survival, is punished about 2.5x more weakly than
  intended. Its net size (-0.2) is smaller than one step on a hazard (-0.5).
- An earlier wording said "the largest positive signal is waking from a faint". That was wrong; the net signal is
  negative. Removing the burst would only make the faint dip -0.5. Only a small effect is expected; it is not tested.

## 7. Conclusion (honest)

- None of the three registered causes, P, S or D, explains the failure.
  - S and D are refuted by their own conditions.
  - P is formally not refuted, but its control C5 behaves the same. Removing punishment never makes the agent learn (C2 5/10, C4 6/10).
- What is shown:
  - The plasticity loop works on the signal it gets. Bump avoidance is learned 10/10 whenever the bump dip exists and vanishes without it.
  - The learned change is not tied to survival in this world.
  - No condition raises food intake above the frozen twin.
- The registered "none" row points to representation, motor noise or the rule itself. Section 6 notes a weak faint signal (net -0.2), which is untested and expected to matter little.
- Next step: the owner chooses. Any fix needs its own protocol and one run on seeds 0-9.

## Appendix: full seed-by-seed tables (verbatim output of `python -m benchmarks.maze_signal_report`)

Columns:
- diff = faints/1k learning - frozen.
- L, E and N are as defined in the protocol.
- raw DA is per 1k steps, learning arm.
- In C3 and C7, frozen faints are lower because the world has more food. "Better than C0" there compares differences across different worlds.


### C0
| seed | faints/1k learn | frozen | diff | random | food/1k learn / frozen | bumps/1k learn / frozen | quarters learn | quarters frozen | L | E (Q4) | N (Q4) | raw DA/1k learn: food / bump / hazard / faint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 3.50 | 3.45 | +0.05 | 2.95 | 0.55 / 0.55 | 143 / 153 | 3.6 3.2 3.0 4.2 | 3.2 3.8 3.6 3.2 | +0.6 | +0.12 | +65 | +0.15 / -7.04 / -5.28 / -1.75 |
| 101 | 3.40 | 3.60 | -0.20 | 3.10 | 0.35 / 0.35 | 105 / 155 | 3.0 3.2 3.8 3.6 | 3.0 4.0 3.8 3.6 | +0.0 | +0.71 | +70 | +0.10 / -5.20 / -1.25 / -1.70 |
| 102 | 3.55 | 3.45 | +0.10 | 2.90 | 0.55 / 0.60 | 135 / 151 | 3.8 3.8 3.6 3.0 | 3.0 3.4 3.4 4.0 | -1.8 | +0.15 | -50 | +0.16 / -6.64 / -5.85 / -1.78 |
| 103 | 3.30 | 3.00 | +0.30 | 3.10 | 0.70 / 0.75 | 125 / 154 | 3.4 3.2 2.8 3.8 | 2.8 3.0 4.0 2.2 | +1.0 | -0.25 | +19 | +0.19 / -6.20 / -5.23 / -1.65 |
| 104 | 3.50 | 3.15 | +0.35 | 3.60 | 0.45 / 0.75 | 137 / 150 | 3.2 3.0 4.0 3.8 | 3.0 2.4 3.4 3.8 | -0.2 | +0.28 | -36 | +0.13 / -6.78 / -4.00 / -1.75 |
| 105 | 3.50 | 3.15 | +0.35 | 3.20 | 0.30 / 0.65 | 116 / 153 | 3.8 3.6 3.2 3.4 | 2.8 3.6 3.2 3.0 | -0.6 | +0.24 | -88 | +0.08 / -5.78 / -2.00 / -1.75 |
| 106 | 3.30 | 3.35 | -0.05 | 3.50 | 0.45 / 0.55 | 118 / 149 | 3.4 3.2 3.4 3.2 | 3.4 2.8 3.8 3.4 | -0.2 | +0.05 | -16 | +0.14 / -5.82 / -1.20 / -1.65 |
| 107 | 3.35 | 3.30 | +0.05 | 2.65 | 0.50 / 0.55 | 132 / 152 | 3.0 3.4 3.4 3.6 | 2.2 3.6 3.6 3.8 | -1.0 | +0.12 | +36 | +0.15 / -6.55 / -2.85 / -1.68 |
| 108 | 3.50 | 3.55 | -0.05 | 3.55 | 0.30 / 0.40 | 111 / 152 | 3.6 3.6 3.6 3.2 | 3.2 3.2 4.2 3.6 | -0.8 | -0.29 | +81 | +0.09 / -5.51 / -1.83 / -1.75 |
| 109 | 2.10 | 3.40 | -1.30 | 3.20 | 1.70 / 0.65 | 115 / 146 | 2.2 1.8 2.4 2.0 | 3.0 4.2 2.4 4.0 | -1.2 | -0.29 | +43 | +0.32 / -5.69 / -2.62 / -1.05 |
{'learns': False, 'better': 4, 'mean_diff': -0.04000000000000008, 'L_neg': 7, 'E_pos': 7, 'N_better': 4, 'frozen_mean': 3.3400000000000007}

### C1
| seed | faints/1k learn | frozen | diff | random | food/1k learn / frozen | bumps/1k learn / frozen | quarters learn | quarters frozen | L | E (Q4) | N (Q4) | raw DA/1k learn: food / bump / hazard / faint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 2.75 | 3.30 | -0.55 | 2.95 | 1.05 / 0.65 | 154 / 143 | 2.0 3.0 2.8 3.2 | 3.2 4.0 3.2 2.8 | +1.6 | +0.00 | -12 | +0.29 / +0.00 / -2.93 / -1.38 |
| 101 | 3.10 | 3.00 | +0.10 | 3.10 | 0.65 / 0.85 | 156 / 152 | 3.0 3.0 3.0 3.4 | 2.4 2.8 3.0 3.8 | -1.0 | -0.04 | +59 | +0.17 / +0.00 / -1.20 / -1.55 |
| 102 | 3.35 | 3.70 | -0.35 | 2.90 | 0.75 / 0.40 | 155 / 152 | 3.8 3.2 3.6 2.8 | 3.4 3.6 4.0 3.8 | -1.4 | +0.00 | +57 | +0.22 / +0.00 / -5.88 / -1.68 |
| 103 | 3.55 | 3.25 | +0.30 | 3.10 | 0.30 / 0.60 | 151 / 150 | 3.4 4.0 3.4 3.4 | 3.2 3.0 3.6 3.2 | +0.0 | +0.23 | -15 | +0.09 / +0.00 / -1.58 / -1.78 |
| 104 | 3.05 | 3.60 | -0.55 | 3.60 | 0.90 / 0.40 | 145 / 145 | 2.8 3.8 3.8 1.8 | 3.2 4.0 3.4 3.8 | -1.6 | -0.27 | +13 | +0.25 / +0.00 / -4.48 / -1.53 |
| 105 | 3.40 | 3.35 | +0.05 | 3.20 | 0.45 / 0.55 | 154 / 153 | 2.6 3.8 4.0 3.2 | 2.8 3.6 3.0 4.0 | -0.6 | - | - | +0.13 / +0.00 / -2.15 / -1.70 |
| 106 | 3.45 | 3.20 | +0.25 | 3.50 | 0.60 / 0.55 | 146 / 149 | 3.0 4.0 3.8 3.0 | 3.2 3.2 2.6 3.8 | -0.6 | +0.08 | +18 | +0.17 / +0.00 / -5.25 / -1.73 |
| 107 | 3.30 | 3.00 | +0.30 | 2.65 | 0.45 / 0.80 | 145 / 152 | 2.8 3.4 3.4 3.6 | 2.4 2.8 3.4 3.4 | -0.2 | +0.05 | -87 | +0.13 / +0.00 / -0.83 / -1.65 |
| 108 | 3.40 | 3.35 | +0.05 | 3.55 | 0.45 / 0.55 | 147 / 151 | 2.6 3.6 3.2 4.2 | 3.0 3.0 4.0 3.4 | +1.2 | - | - | +0.12 / +0.00 / -1.98 / -1.70 |
| 109 | 3.10 | 2.90 | +0.20 | 3.20 | 0.85 / 0.90 | 148 / 150 | 3.4 2.0 3.0 4.0 | 3.0 3.2 2.6 2.8 | +0.8 | - | - | +0.21 / +0.00 / -4.55 / -1.55 |
{'learns': False, 'better': 3, 'mean_diff': -0.019999999999999928, 'L_neg': 6, 'E_pos': 4, 'N_better': 3, 'frozen_mean': 3.2649999999999997, 'better_than_C0': 4}

### C2
| seed | faints/1k learn | frozen | diff | random | food/1k learn / frozen | bumps/1k learn / frozen | quarters learn | quarters frozen | L | E (Q4) | N (Q4) | raw DA/1k learn: food / bump / hazard / faint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 3.05 | 3.45 | -0.40 | 2.95 | 0.80 / 0.55 | 148 / 153 | 3.6 2.8 2.6 3.2 | 3.2 3.8 3.6 3.2 | -0.4 | -0.05 | +15 | +0.22 / +0.00 / -3.23 / -1.53 |
| 101 | 3.15 | 3.60 | -0.45 | 3.10 | 0.75 / 0.35 | 148 / 155 | 2.6 3.4 3.8 2.8 | 3.0 4.0 3.8 3.6 | -0.4 | -0.02 | +32 | +0.19 / +0.00 / -3.33 / -1.58 |
| 102 | 3.45 | 3.45 | +0.00 | 2.90 | 0.60 / 0.60 | 151 / 151 | 3.6 3.4 3.6 3.2 | 3.0 3.4 3.4 4.0 | -1.4 | +0.01 | -63 | +0.17 / +0.00 / -5.38 / -1.73 |
| 103 | 3.50 | 3.00 | +0.50 | 3.10 | 0.40 / 0.75 | 148 / 154 | 3.2 3.2 4.0 3.6 | 2.8 3.0 4.0 2.2 | +1.0 | -0.30 | +14 | +0.12 / +0.00 / -2.35 / -1.75 |
| 104 | 3.15 | 3.15 | +0.00 | 3.60 | 0.60 / 0.75 | 148 / 150 | 2.8 3.0 3.6 3.2 | 3.0 2.4 3.4 3.8 | -0.4 | +0.11 | -11 | +0.17 / +0.00 / -1.25 / -1.58 |
| 105 | 3.05 | 3.15 | -0.10 | 3.20 | 0.70 / 0.65 | 160 / 153 | 3.2 3.0 2.6 3.4 | 2.8 3.6 3.2 3.0 | +0.0 | -0.11 | -71 | +0.19 / +0.00 / -0.75 / -1.53 |
| 106 | 3.25 | 3.35 | -0.10 | 3.50 | 0.70 / 0.55 | 147 / 149 | 3.0 3.4 3.4 3.2 | 3.4 2.8 3.8 3.4 | +0.2 | -0.10 | -49 | +0.18 / +0.00 / -4.53 / -1.62 |
| 107 | 3.35 | 3.30 | +0.05 | 2.65 | 0.55 / 0.55 | 144 / 152 | 3.2 3.8 3.8 2.6 | 2.2 3.6 3.6 3.8 | -2.2 | +0.10 | -14 | +0.16 / +0.00 / -2.75 / -1.68 |
| 108 | 3.15 | 3.55 | -0.40 | 3.55 | 0.65 / 0.40 | 148 / 152 | 2.4 3.8 3.2 3.2 | 3.2 3.2 4.2 3.6 | +0.4 | -0.24 | -20 | +0.17 / +0.00 / -2.18 / -1.58 |
| 109 | 3.50 | 3.40 | +0.10 | 3.20 | 0.50 / 0.65 | 153 / 146 | 3.6 3.8 3.2 3.4 | 3.0 4.2 2.4 4.0 | -1.2 | -0.25 | +93 | +0.13 / +0.00 / -4.53 / -1.75 |
{'learns': False, 'better': 5, 'mean_diff': -0.08000000000000003, 'L_neg': 6, 'E_pos': 3, 'N_better': 6, 'frozen_mean': 3.3400000000000007, 'better_than_C0': 7}

### C3
| seed | faints/1k learn | frozen | diff | random | food/1k learn / frozen | bumps/1k learn / frozen | quarters learn | quarters frozen | L | E (Q4) | N (Q4) | raw DA/1k learn: food / bump / hazard / faint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 1.55 | 1.85 | -0.30 | 1.60 | 2.05 / 1.85 | 106 / 154 | 2.4 1.6 0.8 1.4 | 1.6 2.6 1.8 1.4 | -0.8 | +0.08 | +38 | +0.56 / -5.22 / -3.25 / -0.78 |
| 101 | 1.70 | 1.60 | +0.10 | 1.55 | 1.80 / 2.30 | 114 / 148 | 1.6 1.4 2.6 1.2 | 0.4 1.2 2.2 2.6 | -2.6 | -0.06 | +103 | +0.50 / -5.69 / -1.00 / -0.85 |
| 102 | 1.65 | 1.65 | +0.00 | 1.90 | 2.00 / 2.20 | 120 / 153 | 2.2 1.2 1.8 1.4 | 1.8 2.2 0.6 2.0 | -1.0 | +0.14 | -10 | +0.50 / -5.97 / -2.93 / -0.83 |
| 103 | 1.75 | 2.15 | -0.40 | 0.55 | 1.90 / 1.75 | 127 / 154 | 1.8 1.6 2.2 1.4 | 2.2 1.8 3.0 1.6 | +0.2 | +0.02 | +103 | +0.46 / -6.28 / -2.45 / -0.88 |
| 104 | 2.20 | 2.35 | -0.15 | 2.35 | 1.65 / 1.45 | 143 / 151 | 2.6 1.4 2.2 2.6 | 1.8 2.6 2.4 2.6 | -0.8 | +0.32 | +15 | +0.45 / -7.07 / -5.38 / -1.10 |
| 105 | 1.65 | 1.30 | +0.35 | 2.25 | 2.00 / 2.35 | 125 / 149 | 1.6 1.2 2.4 1.4 | 0.6 1.2 1.8 1.6 | -1.2 | +0.10 | -146 | +0.49 / -6.23 / -2.60 / -0.83 |
| 106 | 1.70 | 1.55 | +0.15 | 1.55 | 2.45 / 2.25 | 122 / 143 | 0.6 0.2 3.4 2.6 | 0.8 1.6 1.8 2.0 | +0.8 | -0.08 | -17 | +0.42 / -6.01 / -4.60 / -0.85 |
| 107 | 2.00 | 2.25 | -0.25 | 2.35 | 1.70 / 1.60 | 134 / 153 | 2.4 2.0 2.6 1.0 | 1.4 2.2 2.4 3.0 | -3.0 | +0.18 | -6 | +0.45 / -6.69 / -2.35 / -1.00 |
| 108 | 1.65 | 2.20 | -0.55 | 1.65 | 2.05 / 1.65 | 127 / 151 | 1.8 1.8 1.6 1.4 | 1.6 1.2 2.8 3.2 | -2.0 | -0.17 | +33 | +0.53 / -6.31 / -3.48 / -0.83 |
| 109 | 1.10 | 1.05 | +0.05 | 1.30 | 2.65 / 3.00 | 100 / 153 | 1.2 1.8 0.0 1.4 | 0.4 0.4 1.4 2.0 | -1.4 | +0.10 | +6 | +0.43 / -5.01 / -0.60 / -0.55 |
{'learns': False, 'better': 5, 'mean_diff': -0.09999999999999995, 'L_neg': 8, 'E_pos': 7, 'N_better': 4, 'frozen_mean': 1.795, 'better_than_C0': 6}

### C4
| seed | faints/1k learn | frozen | diff | random | food/1k learn / frozen | bumps/1k learn / frozen | quarters learn | quarters frozen | L | E (Q4) | N (Q4) | raw DA/1k learn: food / bump / hazard / faint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 3.35 | 3.45 | -0.10 | 2.95 | 0.65 / 0.55 | 177 / 153 | 3.0 2.4 4.2 3.8 | 3.2 3.8 3.6 3.2 | +0.8 | +0.03 | -30 | +0.18 / +0.00 / +0.00 / +0.00 |
| 101 | 3.40 | 3.60 | -0.20 | 3.10 | 0.45 / 0.35 | 147 / 155 | 3.0 3.2 4.0 3.4 | 3.0 4.0 3.8 3.6 | -0.2 | -0.05 | +13 | +0.12 / +0.00 / +0.00 / +0.00 |
| 102 | 3.10 | 3.45 | -0.35 | 2.90 | 0.65 / 0.60 | 141 / 151 | 2.4 3.0 3.2 3.8 | 3.0 3.4 3.4 4.0 | +0.4 | +0.13 | +58 | +0.20 / +0.00 / +0.00 / +0.00 |
| 103 | 3.20 | 3.00 | +0.20 | 3.10 | 0.65 / 0.75 | 165 / 154 | 3.4 3.2 2.0 4.2 | 2.8 3.0 4.0 2.2 | +1.4 | - | - | +0.20 / +0.00 / +0.00 / +0.00 |
| 104 | 3.40 | 3.15 | +0.25 | 3.60 | 0.75 / 0.75 | 160 / 150 | 3.4 3.6 3.2 3.4 | 3.0 2.4 3.4 3.8 | -0.8 | +0.03 | -12 | +0.22 / +0.00 / +0.00 / +0.00 |
| 105 | 3.45 | 3.15 | +0.30 | 3.20 | 0.55 / 0.65 | 167 / 153 | 3.6 3.4 3.6 3.2 | 2.8 3.6 3.2 3.0 | -0.6 | +0.00 | -62 | +0.15 / +0.00 / +0.00 / +0.00 |
| 106 | 3.25 | 3.35 | -0.10 | 3.50 | 0.55 / 0.55 | 171 / 149 | 2.8 3.6 2.6 4.0 | 3.4 2.8 3.8 3.4 | +1.2 | - | - | +0.16 / +0.00 / +0.00 / +0.00 |
| 107 | 3.30 | 3.30 | +0.00 | 2.65 | 0.65 / 0.55 | 176 / 152 | 2.6 3.4 3.6 3.6 | 2.2 3.6 3.6 3.8 | -0.6 | +0.09 | -48 | +0.19 / +0.00 / +0.00 / +0.00 |
| 108 | 3.45 | 3.55 | -0.10 | 3.55 | 0.50 / 0.40 | 129 / 152 | 2.8 4.2 3.8 3.0 | 3.2 3.2 4.2 3.6 | -0.2 | -0.47 | -7 | +0.13 / +0.00 / +0.00 / +0.00 |
| 109 | 3.35 | 3.40 | -0.05 | 3.20 | 0.60 / 0.65 | 174 / 146 | 2.4 4.0 3.2 3.8 | 3.0 4.2 2.4 4.0 | +0.4 | -0.30 | +99 | +0.17 / +0.00 / +0.00 / +0.00 |
{'learns': False, 'better': 6, 'mean_diff': -0.015000000000000036, 'L_neg': 5, 'E_pos': 4, 'N_better': 5, 'frozen_mean': 3.3400000000000007, 'better_than_C0': 8}

### C5
| seed | faints/1k learn | frozen | diff | random | food/1k learn / frozen | bumps/1k learn / frozen | quarters learn | quarters frozen | L | E (Q4) | N (Q4) | raw DA/1k learn: food / bump / hazard / faint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 2.85 | 3.45 | -0.60 | 2.95 | 1.00 / 0.55 | 126 / 153 | 3.4 2.8 2.6 2.6 | 3.2 3.8 3.6 3.2 | -0.8 | -0.06 | +10 | +0.00 / -6.23 / -3.45 / -1.43 |
| 101 | 3.25 | 3.60 | -0.35 | 3.10 | 0.60 / 0.35 | 135 / 155 | 2.6 3.0 3.4 4.0 | 3.0 4.0 3.8 3.6 | +0.8 | - | - | +0.00 / -6.69 / -3.03 / -1.62 |
| 102 | 3.50 | 3.45 | +0.05 | 2.90 | 0.40 / 0.60 | 123 / 151 | 4.0 2.4 4.2 3.4 | 3.0 3.4 3.4 4.0 | -1.6 | +0.05 | -58 | +0.00 / -6.08 / -3.48 / -1.75 |
| 103 | 3.20 | 3.00 | +0.20 | 3.10 | 0.65 / 0.75 | 121 / 154 | 2.2 4.2 3.0 3.4 | 2.8 3.0 4.0 2.2 | +1.8 | -0.23 | +18 | +0.00 / -6.00 / -2.55 / -1.60 |
| 104 | 3.40 | 3.15 | +0.25 | 3.60 | 0.55 / 0.75 | 139 / 150 | 3.4 3.0 3.8 3.4 | 3.0 2.4 3.4 3.8 | -0.8 | -0.08 | -65 | +0.00 / -6.84 / -3.78 / -1.70 |
| 105 | 3.15 | 3.15 | +0.00 | 3.20 | 0.65 / 0.65 | 133 / 153 | 3.4 2.2 3.8 3.2 | 2.8 3.6 3.2 3.0 | -0.4 | -0.06 | -24 | +0.00 / -6.57 / -2.60 / -1.58 |
| 106 | 3.45 | 3.35 | +0.10 | 3.50 | 0.35 / 0.55 | 118 / 149 | 2.6 3.6 3.4 4.2 | 3.4 2.8 3.8 3.4 | +1.6 | - | - | +0.00 / -5.87 / -1.78 / -1.73 |
| 107 | 3.10 | 3.30 | -0.20 | 2.65 | 0.70 / 0.55 | 124 / 152 | 2.8 3.4 2.6 3.6 | 2.2 3.6 3.6 3.8 | -0.8 | +0.00 | -12 | +0.00 / -6.17 / -2.25 / -1.55 |
| 108 | 3.60 | 3.55 | +0.05 | 3.55 | 0.40 / 0.40 | 142 / 152 | 4.0 3.2 3.4 3.8 | 3.2 3.2 4.2 3.6 | -0.6 | -0.50 | -30 | +0.00 / -7.01 / -4.17 / -1.80 |
| 109 | 3.15 | 3.40 | -0.25 | 3.20 | 0.65 / 0.65 | 123 / 146 | 3.4 2.8 3.2 3.2 | 3.0 4.2 2.4 4.0 | -1.2 | -0.12 | +59 | +0.00 / -6.11 / -2.55 / -1.58 |
{'learns': False, 'better': 4, 'mean_diff': -0.07500000000000004, 'L_neg': 7, 'E_pos': 1, 'N_better': 5, 'frozen_mean': 3.3400000000000007, 'better_than_C0': 7}

### C6
| seed | faints/1k learn | frozen | diff | random | food/1k learn / frozen | bumps/1k learn / frozen | quarters learn | quarters frozen | L | E (Q4) | N (Q4) | raw DA/1k learn: food / bump / hazard / faint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 3.40 | 3.45 | -0.05 | 2.95 | 0.70 / 0.55 | 140 / 153 | 3.4 4.0 4.0 2.2 | 3.2 3.8 3.6 3.2 | -1.2 | +0.04 | -32 | +0.18 / -6.88 / -6.35 / -1.70 |
| 101 | 3.20 | 3.60 | -0.40 | 3.10 | 0.60 / 0.35 | 118 / 155 | 3.0 3.8 3.4 2.6 | 3.0 4.0 3.8 3.6 | -1.0 | -0.02 | +83 | +0.18 / -5.85 / -1.45 / -1.60 |
| 102 | 3.10 | 3.45 | -0.35 | 2.90 | 0.90 / 0.60 | 137 / 151 | 2.2 3.4 3.8 3.0 | 3.0 3.4 3.4 4.0 | -0.2 | +0.30 | -37 | +0.27 / -6.78 / -5.35 / -1.55 |
| 103 | 3.40 | 3.00 | +0.40 | 3.10 | 0.60 / 0.75 | 133 / 154 | 3.4 4.2 2.6 3.4 | 2.8 3.0 4.0 2.2 | +0.6 | -0.17 | +14 | +0.16 / -6.58 / -4.30 / -1.70 |
| 104 | 3.50 | 3.15 | +0.35 | 3.60 | 0.30 / 0.75 | 119 / 150 | 3.2 3.8 3.2 3.8 | 3.0 2.4 3.4 3.8 | -0.2 | - | - | +0.09 / -5.94 / -1.70 / -1.75 |
| 105 | 3.20 | 3.15 | +0.05 | 3.20 | 0.70 / 0.65 | 123 / 153 | 3.0 3.8 2.6 3.4 | 2.8 3.6 3.2 3.0 | +0.2 | +0.34 | -48 | +0.21 / -6.10 / -3.55 / -1.60 |
| 106 | 3.30 | 3.35 | -0.05 | 3.50 | 0.65 / 0.55 | 123 / 149 | 3.4 3.8 3.0 3.0 | 3.4 2.8 3.8 3.4 | -0.4 | +0.38 | -28 | +0.18 / -6.06 / -4.98 / -1.65 |
| 107 | 3.40 | 3.30 | +0.10 | 2.65 | 0.40 / 0.55 | 125 / 152 | 3.0 3.8 3.2 3.6 | 2.2 3.6 3.6 3.8 | -1.0 | +0.53 | -10 | +0.11 / -6.23 / -1.45 / -1.70 |
| 108 | 3.45 | 3.55 | -0.10 | 3.55 | 0.45 / 0.40 | 133 / 152 | 3.0 3.8 4.2 2.8 | 3.2 3.2 4.2 3.6 | -0.6 | -0.42 | +42 | +0.13 / -6.62 / -3.35 / -1.73 |
| 109 | 2.80 | 3.40 | -0.60 | 3.20 | 0.85 / 0.65 | 106 / 146 | 2.4 2.6 2.4 3.8 | 3.0 4.2 2.4 4.0 | +0.4 | -0.30 | -16 | +0.21 / -5.28 / -1.05 / -1.40 |
{'learns': False, 'better': 6, 'mean_diff': -0.06499999999999999, 'L_neg': 7, 'E_pos': 5, 'N_better': 6, 'frozen_mean': 3.3400000000000007, 'better_than_C0': 5}

### C7
| seed | faints/1k learn | frozen | diff | random | food/1k learn / frozen | bumps/1k learn / frozen | quarters learn | quarters frozen | L | E (Q4) | N (Q4) | raw DA/1k learn: food / bump / hazard / faint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 1.85 | 1.85 | +0.00 | 1.60 | 1.75 / 1.85 | 116 / 154 | 1.2 1.8 2.8 1.6 | 1.6 2.6 1.8 1.4 | +0.6 | +0.10 | +13 | +0.48 / -5.74 / -1.88 / -0.93 |
| 101 | 2.35 | 1.60 | +0.75 | 1.55 | 1.60 / 2.30 | 135 / 148 | 1.6 2.4 2.8 2.6 | 0.4 1.2 2.2 2.6 | -1.2 | +0.14 | +35 | +0.43 / -6.65 / -6.73 / -1.18 |
| 102 | 1.25 | 1.65 | -0.40 | 1.90 | 2.30 / 2.20 | 108 / 153 | 1.4 0.8 1.6 1.2 | 1.8 2.2 0.6 2.0 | -0.4 | +0.04 | +27 | +0.51 / -5.37 / -2.02 / -0.62 |
| 103 | 1.45 | 2.15 | -0.70 | 0.55 | 2.05 / 1.75 | 104 / 154 | 0.6 2.0 1.4 1.8 | 2.2 1.8 3.0 1.6 | +1.8 | +0.02 | +53 | +0.52 / -5.16 / -0.98 / -0.73 |
| 104 | 1.90 | 2.35 | -0.45 | 2.35 | 1.95 / 1.45 | 138 / 151 | 2.4 1.0 1.4 2.8 | 1.8 2.6 2.4 2.6 | -0.4 | +0.01 | +6 | +0.55 / -6.83 / -5.38 / -0.95 |
| 105 | 1.05 | 1.30 | -0.25 | 2.25 | 2.90 / 2.35 | 116 / 149 | 0.4 1.2 1.0 1.6 | 0.6 1.2 1.8 1.6 | +0.2 | +0.00 | -119 | +0.43 / -5.76 / -2.78 / -0.53 |
| 106 | 1.90 | 1.55 | +0.35 | 1.55 | 1.95 / 2.25 | 127 / 143 | 1.4 1.4 2.4 2.4 | 0.8 1.6 1.8 2.0 | -0.2 | -0.14 | -21 | +0.46 / -6.26 / -5.23 / -0.95 |
| 107 | 1.85 | 2.25 | -0.40 | 2.35 | 1.65 / 1.60 | 111 / 153 | 2.0 1.6 2.0 1.8 | 1.4 2.2 2.4 3.0 | -1.8 | +0.20 | +13 | +0.47 / -5.52 / -0.62 / -0.93 |
| 108 | 1.85 | 2.20 | -0.35 | 1.65 | 2.10 / 1.65 | 125 / 151 | 1.2 2.0 2.2 2.0 | 1.6 1.2 2.8 3.2 | -0.8 | -0.34 | +66 | +0.44 / -6.19 / -4.08 / -0.93 |
| 109 | 1.30 | 1.05 | +0.25 | 1.30 | 2.35 / 3.00 | 107 / 153 | 1.2 1.8 0.8 1.4 | 0.4 0.4 1.4 2.0 | -1.4 | +0.10 | +12 | +0.44 / -5.35 / -0.18 / -0.65 |
{'learns': False, 'better': 6, 'mean_diff': -0.11999999999999997, 'L_neg': 7, 'E_pos': 8, 'N_better': 2, 'frozen_mean': 1.795, 'better_than_C0': 7}
