# Results: dream (DQN + self-learned world model) — NOT SHOWN

Protocol: research/PROTOCOL_DREAM.md (9b36540, before code). Code: 78e618b. Command: `python -m benchmarks.dream run`
(2026-12-23, seeds 750-754, each once, 25 000-step life, score = food in the last 5 000 steps). Raw: raw_results/dream/.

| arm | food per seed 750..754 | mean | faints (last 5 000) |
|---|---|---|---|
| map (hand-written) | 13 11 15 17 15 | 14.2 | 5 7 3 0 3 |
| dream | 11 11 7 7 4 | 8.0 | 6 5 11 11 14 |
| dqn | 15 5 0 9 7 | 7.2 | 1 13 19 8 9 |
| dqn_replay (4 updates/step) | 0 5 16 1 5 | 5.4 | 19 13 0 19 14 |
| random | 2 1 8 7 0 | 3.6 | 18 20 12 12 20 |

**Registered readings.** "The learned model helps" (dream > dqn_replay on 5/5): **no**, 3/5. "Dreaming beats plain DQN"
(5/5): **no**, 2/5. Both are reported as not shown.

**Other observations (not registered, no claim).**
- The model did learn to predict the next sensation (final batch MSE 0.0004-0.0019), yet that did not turn into more food.
- More replay alone did not help: dqn_replay > dqn on 1/5. DQN's scores swing from 0 to 16 between seeds; with five
  seeds none of the three learners can be separated from the others.
- In this run plain dqn beat random on only 4/5 seeds (5/5 in ten-ways, seeds 740-744): "DQN works" is weaker than it looked.
- dream had the smallest spread (4-11) and beat random on 3/5 (random got 8 and 7 on two mazes).
- The hand-written map stays ahead of every learner (4/5 against dream and against dqn_replay).

**Limits.** Five seeds, one world, one life length. One-step model, random imagined actions, imagined rewards read from
predicted energy; a failure of this simple version says nothing about learned models in general. Energy bill: not
measured (gradient learners; q-updates per life: dqn 24 000, dqn_replay 96 000, dream 24 000 real + 66 000 imagined).
