"""Baseline 1: the random agent. What "no mind at all" looks like."""
from __future__ import annotations

import numpy as np

from common.seeding import stream
from world.config import N_ACTIONS


class RandomAgent:
    def __init__(self, seed: int = 0):
        self._rng = stream(seed, "agent.random")

    def act(self, obs: np.ndarray) -> int:
        return int(self._rng.integers(N_ACTIONS))
