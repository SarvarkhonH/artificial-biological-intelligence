# Lessons from the rat (Kalamush phase, 2026-10-03)

Before ABI we built a classical artificial rat: a 2D world, drives (hunger, pain, curiosity) and two brains —
a neural actor-critic with a JEPA-style world model (v1, backprop) and a backprop-free "Graph Mind" (v2). All
numbers below are from multi-seed experiments with 95% intervals; full logs lived in the Kalamush repository.

## 1. "Forgetting" was camping, not forgetting
Both brains learned to survive and then collapsed, again and again. We spent a day treating it as
catastrophic forgetting (longer horizon — rejected; advantage normalisation, entropy, sleep — no single fix).
The decisive evidence came from the Graph Mind, which **cannot** overwrite knowledge (tested), yet oscillated too.
Instrumenting one life showed the truth:
- From 10k to 35k steps it had 0 faints. About 2 400 of every 2 500 actions were EAT next to one food source, which regrew every 300 steps.
- A stray step displaced it into places its map had never covered (46 → 117 new concepts), and it collapsed.
- The world itself was at fault. In that world an omniscient agent restricted to ONE food source survived perfectly (0.00 faints/1k), so camping was optimal and the rest of the map was never learned.
**Lesson:** the world shapes the mind. Check every environment with an oracle and a "camper" before using it.

## 2. In a world that demands a map, neither brain beat random
With 10 food sources regrowing every 1 200 steps, the oracle survives (0.28 faints/1k) and a camper dies (3.65).
In that world, over 100k steps × 4 seeds, the faint rates (lower is better) were:

| agent | faints/1k |
|---|---|
| random | 2.78 |
| brain v1 | 2.79 |
| Graph Mind | 2.84 |

**Lesson:** the honest gap to real spatial intelligence is large. Earlier "successes" were the camping strategy.

## 3. Learned place cells do emerge in a neural brain
In the long-lived rat (1M+ steps), 113–187 of 256 recurrent units carried > 0.1 bits of spatial
information (max 1.8 bits). An untrained brain on the same maze had 0 such units (max 0.07 bits).
**Lesson:** a map-like code can be learned from egocentric senses alone — but having it did not by itself
produce map-based behaviour (lesson 2).

## 4. Smaller lessons
- Learning-progress curiosity at weight 0.3 did not help survival, and may have hurt it.
- A longer planning horizon (γ 0.999) made things worse.
- An optimistic novelty bonus fed on self-loops ("curious by standing still"). Novelty must belong to untried actions only.
- Coding distance linearly made forward motion invisible to a view-matching perception, so it was changed to 1/distance.
- Perception is the bottleneck. Turning continuous senses into the right "places" is the hard part.
- Engineering: never run more parallel lives than RAM allows. One out-of-memory event killed a 1M-step life.
