# Protocol: evo-world v1 - a world where a reflex is not enough

Written 2026-12-21 before the v1 code and before any v1 run. Branch `evo-world`. Owner's instruction: "davom et".

## What v0 showed (smoke, 1 seed, not evidence)
300 generations: food per life rose from ~2 to ~175, but the same genome with plasticity OFF scored the same
(88.0/87.6 vs 87.9/87.6). Food was visible, so an innate "go to what you see" reflex was enough.

## v1 world (fixed before any run)
- 11 x 11 grid, 4 sites at (2,2), (2,8), (8,2), (8,8). **Food is invisible.** One site is good; stepping on it gives
  food if >= 4 steps passed since the last meal there. Which site is good is random per life and **changes once**
  at a random step in [250, 350] of a 600-step life.
- The creature senses only: its position, whether it stands on a site, whether it just ate, energy, a constant.
- **Activity is wiped every 30 steps** (h = 0); synapses are not. So memory longer than 30 steps must be in synapses.
- Brain and rule as v0: 32 neurons, dH = eta * m * (A pre post + B pre + C post + D), own neuromodulator, no gradients.
- Evolution: OpenAI-ES, population 256, 8 worlds per genome, 300 generations, sigma 0.1, lr 0.05. Fitness = food.

## Arms and seeds
Evolution seeds 1, 2, 3, each once, for two conditions: `plastic` (rule active during evolution) and `fixed`
(plasticity off during evolution: the best a creature with only 30-step activity memory can do).
Test: final mean genome on 512 worlds never used in evolution (keys from seed 10 000 + seed).

## Registered checks (each on 3/3 seeds to pass)
- **P1 learning is used:** the `plastic` genome eats >= 20% more with plasticity ON than the same genome with it OFF.
- **P2 learning beats the best reflex:** `plastic` (ON) eats >= 20% more than the `fixed`-evolved genome.
- **P3 relearning:** food in the last 100 steps of life >= 0.8 x food in the 100 steps before the switch.
- **P4 improvement within a life:** food in the 100 steps before the switch > food in the first 100 steps.
Also reported: random genome, and all four time windows per arm.

## Limits stated now
- Passing shows lifetime learning of ONE hidden fact in a toy world. It is not general intelligence and says
  nothing about consciousness. Failing P1 with P2 passing would mean the test is mis-specified; reported as is.
- No constant is changed after a run; no seed is run twice.
