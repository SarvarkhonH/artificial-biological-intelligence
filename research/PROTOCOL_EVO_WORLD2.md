# Protocol: evo-world v2 - creatures share a world and compete

Written 2026-12-22, before the registered run. Order, stated honestly: the code (`evo/world2.py`) and a 10-generation
smoke on debugging seed 900 came first; no constant was changed after the smoke and seed 900 is not evidence.
Owner approved the direction in chat ("Ok").

## Why
v0 and v1: a creature living alone became only as clever as the world I designed (a reflex). In nature the
difficulty comes from other animals. Here 8 creatures share food, so the best place depends on where the rest are.

## World and creatures (fixed)
9 x 9 grid, 4 sites with stock (cap 3). One site is rich (+1 every 2 steps), three poor (+1 every 16); the rich one
is random per life and changes once in steps 150-250 of a 400-step life. Food is invisible; one unit per creature
per step from the site it stands on, eating order by luck. Senses: position, on-site, ate, energy, constant.
Activity wiped every 30 steps. Brain and rule as v1. Evolution: OpenAI-ES, population 256 in 32 arenas of 8 with
random rivals, 4 worlds, **600 generations**, sigma 0.1, lr 0.05.

## Arms, seeds, test
Evolution seeds **11, 12, 13**, each once, arms `plastic` and `fixed` (rule off during evolution).
Test on 256 unseen worlds (keys from 20 000 + seed), 4 creatures against 4 in the same arena:
- **P1 learning is used:** the plastic genome with its rule ON eats >= 20% more than the same genome with the rule
  OFF, competing head to head. 3/3 seeds.
- **P2 learning wins:** the plastic-evolved genome eats >= 20% more than the fixed-evolved genome, head to head. 3/3.
Reported too: food before/after the switch, and each against a random genome.

## Limits
Passing = lifetime learning evolved under competition in a toy world; nothing about general intelligence or
consciousness. No constant changed after a run; no seed run twice; failures reported in full.
