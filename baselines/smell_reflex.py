"""Baseline (D02): the smell reflex. A hand-coded bacterium-with-eyes, no memory, no learning.

Reads only the observation vector. Rules, in order:
1. food seen within reach -> eat (never twice in a row);
2. food seen -> turn toward the closest food ray, else go forward (visual taxis);
3. bumped -> tumble (a short burst of turns in one random direction); wall close ahead -> turn to the side
   whose rays are longer (obstacle avoidance by sight);
4. chemotaxis (run-and-tumble): smell is compared only across a FORWARD move; if it dropped by more than
   `drop`, tumble. With smell off this is a persistent random walk;
5. occasionally nibble (eat on the spot) - the only way a memoryless agent can find hidden food;
6. otherwise go forward, with a small chance of a spontaneous tumble.
Not used: "eat when smell is strong". Measured 2026-10-03: with 3 food sources smell is >= 0.47 at the median
step and clipped at 1.0 at the 90th percentile, so a strong smell does not mean food is in reach.
Parameters set once by the Evaluator (2026-10-03, wall in {0.45, 0.75, 1.0}, 5 seeds x 20k steps, default world):
wall=0.75 gave the fewest faints. Measured then: smell on 2.79 faints/1k, smell off 2.99, random ~3.1. A memoryless
reflex eats ~1 food/1k steps; breaking even needs ~4.
If the organism cannot beat this, it learned nothing (D02).
"""
from __future__ import annotations

import numpy as np

from common.seeding import stream
from world.config import EAT, FORWARD, N_TYPES, T_FOOD, TURN_LEFT, TURN_RIGHT, Senses


class SmellReflexAgent:
    def __init__(self, obs_layout, seed: int = 0, reach: float = 0.3, drop: float = 0.03,
                 tumble_p: float = 0.05, nibble_p: float = 0.03, wall: float = 0.75):
        self.L = obs_layout
        self.n = obs_layout.n_rays
        self.max_range = Senses().max_range
        self.reach, self.drop, self.tumble_p, self.nibble_p, self.wall = reach, drop, tumble_p, nibble_p, wall
        self._rng = stream(seed, "agent.smell_reflex")
        self._before = None        # smell when the last forward move was chosen
        self._turns, self._turn_dir, self._last = 0, TURN_LEFT, -1

    def _tumble(self) -> int:
        self._turns = int(self._rng.integers(0, 5))
        self._turn_dir = TURN_LEFT if self._rng.random() < 0.5 else TURN_RIGHT
        return self._turn_dir

    def act(self, obs: np.ndarray) -> int:
        a = self._choose(obs)
        self._last = a
        return a

    def _choose(self, obs) -> int:
        L, n = self.L, self.n
        smell, touch = float(obs[L.smell]), float(obs[L.touch])
        moved_from, self._before = self._before, None
        dist = obs[L.ray_dist] * self.max_range
        food = np.nonzero(obs[L.ray_type].reshape(n, N_TYPES)[:, T_FOOD] > 0.5)[0]
        if len(food):
            j = food[np.argmin(dist[food])]
            if dist[j] < self.reach and self._last != EAT:
                return EAT
            centre = (n - 1) / 2
            if j < centre - 1.5:
                return TURN_LEFT
            if j > centre + 1.5:
                return TURN_RIGHT
            self._before = smell
            return FORWARD
        if touch > 0:
            return self._tumble()
        c = n // 2
        if self._turns == 0 and dist[c - 1:c + 2].min() < self.wall:     # wall ahead: turn to the more open side
            return TURN_LEFT if dist[:c].mean() > dist[c + 1:].mean() else TURN_RIGHT
        if self._turns > 0:
            self._turns -= 1
            return self._turn_dir
        if moved_from is not None and smell < moved_from - self.drop:
            return self._tumble()
        if self._rng.random() < self.nibble_p and self._last != EAT:
            return EAT
        if self._rng.random() < self.tumble_p:
            return self._tumble()
        self._before = smell
        return FORWARD
