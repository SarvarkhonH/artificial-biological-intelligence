"""Let v1 brains live in World3D without touching organism/ (CLAUDE.md rule 5 still holds: brains see `obs` only).

Both organism/brain.py (Organism) and organism/graph_mind.py (GraphMind) are built from an ObsLayout and read
the observation through its slices. World3D's layout is v1-compatible by construction:

  obs_mode "v1"   → a plain world.env.ObsLayout(n_rays): the SAME vector v1 gives (rays, smell, touch, energy,
                    pain, efference). Brains run exactly as in v1; the extra 3D senses are not given.
  obs_mode "body" → ObsLayout3D: the v1 prefix at the same indices, then whiskers (6), proprioception (5),
                    motor efference (2). `size` covers everything, so Organism's encoder reads all of it;
                    GraphMind reads only the v1 slices it knows (rays, touch, energy, pain).
  obs_mode "full" → "body" + camera pixels (32×16×3 by default). Organism's first layer then sees pixels too.

    agent = make_brain("graph_mind", world, seed=0)
    stats = live(world, agent, steps=5000)
"""
from __future__ import annotations

import time

import numpy as np

from .env import World3D

BRAINS = ("random", "brain_v1", "graph_mind")


def make_brain(kind: str, world: World3D, seed: int = 0, genome=None):
    """A newborn of the given kind, wired to `world.obs_layout` only (no World reference is passed)."""
    L = world.obs_layout
    if kind == "random":
        from baselines.random_agent import RandomAgent
        return RandomAgent(seed)
    if kind == "brain_v1":
        import torch
        torch.set_num_threads(1)
        from organism.brain import Organism
        return Organism(L, genome, seed)
    if kind == "graph_mind":
        from organism.graph_mind import GraphMind
        return GraphMind(L, genome, seed)
    raise ValueError(f"unknown brain {kind!r}; choose from {BRAINS}")


def live(world: World3D, agent, steps: int, on_step=None) -> dict:
    """One stretch of life: the agent gets `obs` only; `info` stays here (D01)."""
    obs = world.observe()
    s0 = dict(world.stats)
    t0 = time.perf_counter()
    agent_s = 0.0
    for _ in range(steps):
        ta = time.perf_counter()
        a = agent.act(obs)
        agent_s += time.perf_counter() - ta
        obs, info = world.step(a)
        if on_step is not None:
            on_step(obs, a, info)
    wall = time.perf_counter() - t0
    d = {k: world.stats[k] - s0.get(k, 0) for k in world.stats}
    return {**d, "steps": steps, "wall_s": wall, "steps_per_s": steps / wall,
            "world_ms_per_step": 1000 * (wall - agent_s) / steps, "agent_ms_per_step": 1000 * agent_s / steps,
            "faints_per_1k": 1000 * d["faints"] / steps, "food_per_1k": 1000 * d["food_eaten"] / steps,
            "energy_end": float(world.energy), "obs_size": int(np.size(obs))}
