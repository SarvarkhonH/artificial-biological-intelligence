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
