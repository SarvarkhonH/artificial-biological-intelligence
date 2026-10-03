"""Agents the benchmark harness can measure. The harness gives an agent `obs` only and keeps `info` (D01).

Protocol: `act(obs) -> int`. An agent MAY also have `bind(world)`; only the privileged oracle does, and the
scenarios call it whenever they hand the agent a world. Nothing else in an agent ever sees the World.
"""
from __future__ import annotations

from functools import partial
from typing import Callable, Protocol, runtime_checkable

import numpy as np

from baselines.random_agent import RandomAgent
from baselines.smell_reflex import SmellReflexAgent

AGENTS = ("random", "smell", "oracle")


@runtime_checkable
class Agent(Protocol):
    def act(self, obs: np.ndarray) -> int: ...


# Oracle knobs per benchmark (fixed here, never tuned on any organism result). See benchmarks/oracle.py.
ORACLE_SETUP = {
    1: dict(map_mode="full", food_mode="omniscient", patience=0),
    2: dict(map_mode="learned", food_mode="perceived", patience=400),
    3: dict(map_mode="learned", food_mode="perceived", patience=0),
    4: dict(map_mode="learned", food_mode="perceived", patience=0),
    5: dict(map_mode="full", food_mode="perceived", patience=0),
    6: dict(map_mode="learned", food_mode="perceived", patience=0),
    7: dict(map_mode="learned", food_mode="perceived", patience=0),
    8: dict(map_mode="full", food_mode="omniscient", patience=0),
}


def make_agent(name: str, seed: int, obs_layout, test: int | None = None) -> Agent:
    if name == "random":
        return RandomAgent(seed)
    if name == "smell":
        return SmellReflexAgent(obs_layout, seed)
    if name == "oracle":
        from .oracle import Oracle, OracleConfig
        return Oracle(None, OracleConfig(**ORACLE_SETUP.get(test or 1, {})), seed)
    raise ValueError(f"unknown agent {name!r}; choose from {AGENTS}")


def factory(name: str, obs_layout, test: int | None = None) -> Callable[[int], Agent]:
    """A newborn-maker for control groups (#4, #7): factory(seed) -> a fresh agent of the same kind."""
    return partial(make_agent, name, obs_layout=obs_layout, test=test)


def bind(agent, world) -> None:
    b = getattr(agent, "bind", None)
    if b is not None:
        b(world)
