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
