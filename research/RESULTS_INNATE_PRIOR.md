# Results: PROTOCOL_INNATE_PRIOR.md (8fdbc4c)

## Step 0 (2026-11-28; runner bf3ed23; run `results/innate_step0/20261128-143308-step0`; tuning seeds 100-109)
- The random agent reproduces C0's `random_faints` on all 10 seeds, so the set-up is identical.

faints/1k, window on (food/1k in brackets):

| seed | random | V1 taxis only | V2 full reflex |
|---|---|---|---|
| 100 | 2.95 (0.85) | 4.55 (0.00) | 3.85 (0.20) |
| 101 | 3.10 (0.65) | 4.35 (0.00) | 1.60 (2.00) |
| 102 | 2.90 (0.90) | 4.45 (0.00) | 3.25 (0.70) |
| 103 | 3.10 (0.70) | 4.45 (0.00) | 3.35 (0.60) |
| 104 | 3.60 (0.65) | 4.25 (0.00) | 2.25 (1.55) |
| 105 | 3.20 (0.60) | 4.30 (0.00) | 1.45 (2.20) |
| 106 | 3.50 (0.55) | 4.30 (0.00) | 2.75 (1.15) |
| 107 | 2.65 (1.00) | 4.55 (0.00) | 3.25 (0.70) |
| 108 | 3.55 (0.45) | 4.55 (0.00) | 3.05 (0.85) |
| 109 | 3.20 (0.75) | 4.60 (0.00) | 0.05 (3.30) |

- Window off is in `results.json`. There V1 ate 0 again, and V2 beat random on 9/10 seeds.
- **Registered decision rule:** V1 beat random on 0/10 seeds (7 needed), so as written, steps 1-3 are not run.
- V2 beat random on 6/10 seeds (window on).

### Design flaw in step 0, found on reading the result (stated, not hidden)
- V1 ate **exactly 0 food in all 20 lives**. The cause is in `baselines/smell_reflex.py` `_choose`: when food is
  visible, the function always returns turn or forward, and nibbling sits only in the "no food visible" branch.
- So with eat-on-reach off, V1 can **never** eat food it sees: it walks into the food and keeps walking.
- That is not what step 0 was meant to stand for. The prior brain picks `eat` by motor noise in every state,
  including while food is visible. V1 therefore measures "taxis with eating blocked", not "taxis with eating left
  to noise".
- The step-0 result is valid for what V1 is, but V1 was the wrong proxy. Under the protocol rules a fix can only
  come as a dated deviation written before a new run. The owner decides whether to accept the stop or to register
  that deviation.

## Step 1 (2026-11-28; under deviation D1; code 014292f; run `results/innate_step1/20261128-172623-step1`)
- Frozen arm only (`exd_frozen` + prior), tuning seeds 100-109, window on decides.
- The random numbers are the same layouts as C0 (identical to step 0's random column).

| w_prior | prior_frozen < random | mean faints/1k | mean diff vs random | food/1k | dominance | bumps/1k | window off: mean, wins |
|---|---|---|---|---|---|---|---|
| 0.25 | 6/10 | 3.23 | +0.05 | 0.70 | 0.19 | 149 | 3.39, 3/10 |
| 1 | 6/10 | 3.14 | -0.04 | 0.78 | 0.21 | 152 | 3.28, 5/10 |
| **3** | **9/10** | **2.78** | **-0.40** | **1.05** | 0.28 | 149 | 3.11, 6/10 |
| 6 | 8/10 | 2.90 | -0.28 | 0.92 | 0.41 | 149 | 2.82, 7/10 |

Per seed (faints/1k, window on):

| seed | random | 0.25 | 1 | 3 | 6 |
|---|---|---|---|---|---|
| 100 | 2.95 | 3.75 | 2.85 | 2.70 | 3.00 |
| 101 | 3.10 | 3.05 | 2.90 | 2.80 | 2.85 |
| 102 | 2.90 | 3.50 | 3.35 | 3.35 | 2.45 |
| 103 | 3.10 | 3.00 | 3.15 | 2.75 | 2.80 |
| 104 | 3.60 | 3.55 | 3.15 | 2.85 | 3.20 |
| 105 | 3.20 | 3.30 | 3.70 | 3.05 | 2.80 |
| 106 | 3.50 | 3.20 | 3.30 | 2.95 | 3.05 |
| 107 | 2.65 | 2.90 | 3.00 | 2.45 | 2.00 |
| 108 | 3.55 | 2.95 | 3.45 | 2.80 | 3.35 |
| 109 | 3.20 | 3.10 | 2.50 | 2.10 | 3.45 |

- **Registered decision** (`decision.json`):
  - stop condition not met: w_prior 3 is below random on 9/10 seeds, and 6 on 8/10;
  - **steps 2-3 run**;
  - **chosen w_prior = 3** (lowest mean faints).
- **Dominance at the chosen value: 0.28.** That is below 0.90, so a null (b) would be read as "learning fails", not as
  "no room to learn".
- For context (descriptive):
  - the frozen C0 brain without the prior had 3.34 faints/1k and 0.58 food/1k on these seeds;
  - the prior at 3 gives 2.78 and 1.05.
  - So the prior roughly doubles intake, without any eat prior.
- Nothing changes after this step. w_prior = 3 is now fixed for steps 2-3.

## Step 2 sanity (2026-11-28; code 014292f; run `results/maze_signal/20261128-183018-h2-step2-sanity`; seeds 100-101, w_prior 3)
- No crash, and all probes are filled.
- This step is reported only and changes nothing.

| arm | seed | faints/1k on | random | food/1k | bumps/1k | dominance | prior weight at end / birth |
|---|---|---|---|---|---|---|---|
| frozen | 100 | 2.70 | 2.95 | 1.05 | 153 | 0.33 | 1.00 |
| frozen | 101 | 2.80 | 3.10 | 1.00 | 146 | 0.24 | 1.00 |
| learn | 100 | 3.05 | 2.95 | 0.80 | 117 | 0.21 | **0.013** |
| learn | 101 | 3.15 | 3.10 | 0.70 | 111 | 0.25 | **0.014** |

- **Observed, stated before step 3: in the learning arm, about 99% of the prior's weight is gone by the end of window on.**
  - On both seeds, the learning arm faints more and eats less than its frozen twin.
  - Bumps fall again (117 / 111 vs 153 / 146).
- Not yet tested (hypothesis only): A shifts every plastic input onto a motor neuron by one common amount and then
  clips at 0. Once the small weights sit at 0, the shift is paid by the large weights, which are the prior synapses.
- This is two tuning seeds and is reported as such. Under the protocol, no parameter may change after step 1.

## Status (2026-11-29): stopped by the owner after step 2; step 3 was NOT run
- **H2 is neither confirmed nor refuted.** Criteria (a), (b) and (c) were never evaluated, and H2 has not used seeds
  0-9.
- The stop came after the step-2 result was known (2 tuning seeds, prior weight about 1% of birth). It is an owner
  decision about the direction of the whole maze track. It is not a registered stop rule and not a finding.
- The 9/10 in step 1 comes from the same seeds that chose w_prior from 4 values, so it is probably optimistic.
- **Correction to step 1's dominance note:** "a null (b) would be read as 'learning fails'" was too broad.
  - It should say: "this rule (B+A) does not add to this prior, and may erase it".
  - A dominance of 0.28 only rules out "no room to change actions".
- **Correction to step 2's hypothesis:** A's shift is the same for all inputs of a neuron and can go up or down. A drains
  the prior only if other inputs to that neuron are potentiated. Direct LTD on the prior synapses is another
  candidate. Neither was tested.
