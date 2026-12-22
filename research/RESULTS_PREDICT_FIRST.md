# Results: PROTOCOL_PREDICT_FIRST.md

## Step 0: can the place be told from one look? (code 11abc79 + memory fix; seeds 700-702, each once)
`python -m benchmarks.aliasing --seeds 700 701 702`. Random walk, 30 000 stored looks, 5 000 test looks, C0 maze.
Method (stated here, the draft only said "count"): nearest stored observation (vision + smell, L2) vs the true place.

| seed | cells / states visited | same cell + heading | same cell | within 1 cell | chance, same cell |
|---|---|---|---|---|---|
| 700 | 97 / 1137 | 0.229 | 0.267 | 0.307 | 0.012 |
| 701 | 99 / 1130 | 0.310 | 0.354 | 0.427 | 0.013 |
| 702 | 99 / 1090 | 0.277 | 0.302 | 0.370 | 0.013 |

**Reading:** one look tells the place about 27-35% of the time (chance 1.2%). The senses carry real information, but
most looks are ambiguous: many places look alike. Limit: one decoder (raw nearest neighbour); a better code could
score higher, so this is a lower bound on what the senses hold, not proof of how much is missing.

**Consequence (as the draft required):** a map built from single looks would merge different places. Before
Tolman-0 the design needs a sense of where the body is that does not depend on the look: path integration from the
creature's own moves (rats have it: head-direction and grid cells), corrected by vision.

## Step 1: Tolman-0 (code 8236d69; `python -m benchmarks.tolman0 run`; run `tolman0/20261222-192454`; 31 s; each seed once)
Food eaten in phase B (5 000 steps; ceiling about 50). Hashes: `RAW_RESULTS_PREDICT_FIRST_SHA256.txt`.

| seed | map_A (lived 20 000 steps without food first) | map_noA (empty memory) | lin_A (reward-only) | random |
|---|---|---|---|---|
| 700 | 12 | 11 | 0 | 3 |
| 701 | 16 | 10 | 7 | 3 |
| 702 | 8 | 12 | 0 | 5 |
| 703 | 15 | 13 | 0 | 2 |
| 704 | 13 | 10 | 0 | 1 |
| 705 | 13 | 9 | 4 | 2 |
| 706 | 9 | 10 | 1 | 3 |
| 707 | 18 | 6 | 0 | 2 |
| 708 | 6 | 11 | 0 | 6 |
| 709 | 16 | 11 | 0 | 2 |
| mean | 12.6 | 10.3 | 1.2 | 2.9 |

**Verdict by the registered rule: latent learning NOT shown.**
- map_A vs map_noA: better on **7/10** (8 needed), mean +2.3, paired 95% CI [-1.27, +5.87] (includes 0). FAIL.
- map_A vs lin_A: better on 10/10, mean +11.4, CI [+8.53, +14.27]. Pass.

**What the run does show (descriptive):**
- A creature that builds a map from its own moves and looks eats about 4x what the random agent eats and about 10x
  the reward-only learner, with or without the food-free phase. Both map arms are far above both baselines.
- The 20 000 food-free steps helped on average (+2.3 food, fewer faints: 7.4 vs 9.6 per run) but not reliably:
  three seeds went the other way (702, 706, 708).
- Where it went wrong, the phase-A map was small or broken up: seed 708 ended phase A with 126 places in its
  largest piece, 19 pieces and 12 rejected joins; seed 707 (best) had 258 places and 1 rejection. Post-hoc reading,
  not tested: the gain depends on how complete the map is, and 20 000 steps do not complete four lattice-maps.

**Not done:** oracle arm; any rerun; any change of constants. A longer phase A, or joining the four lattice-maps,
would each need a new protocol and new seeds.
