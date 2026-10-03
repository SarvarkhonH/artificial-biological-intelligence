"""Development curves: turn a recorded life into numbers that show a mind growing (or not).

Every curve is computed per window of WINDOW steps over the whole life, so the same function
compares a newborn, a random agent and a 10⁶-step-old organism on equal terms.
"""
from __future__ import annotations

import numpy as np

from world.config import N_ACTIONS

from .recorder import EV_ATE, EV_BUMPED, EV_FAINTED, EV_HURT

WINDOW = 1_000


def curves(life: dict[str, np.ndarray], window: int = WINDOW) -> dict[str, np.ndarray]:
    n = len(life["t"]) // window * window
    if n == 0:
        raise ValueError("life shorter than one window")
    w = lambda a: a[:n].reshape(-1, window)
    ev = w(life["events"]).astype(np.int64)
    act = w(life["action"]).astype(np.int64)
    counts = np.stack([(act == a).sum(1) for a in range(N_ACTIONS)], 1) / window
    with np.errstate(divide="ignore", invalid="ignore"):
        ent = -np.nansum(np.where(counts > 0, counts * np.log(counts), 0.0), 1) / np.log(N_ACTIONS)
    # exploration: distinct cells visited in the window (privileged position, humans only)
    cx = np.floor(w(life["x"])).astype(np.int64)
    cy = np.floor(w(life["y"])).astype(np.int64)
    cells = cx * 100_000 + cy
    coverage = np.array([len(np.unique(r)) for r in cells])
    out = {
        "age": (np.arange(len(ev)) + 1) * window,
        "faints_per_1k": (ev & EV_FAINTED > 0).sum(1) * 1000 / window,
        "food_per_1k": (ev & EV_ATE > 0).sum(1) * 1000 / window,
        "bumps_per_1k": (ev & EV_BUMPED > 0).sum(1) * 1000 / window,
        "hurt_per_1k": (ev & EV_HURT > 0).sum(1) * 1000 / window,
        "energy_mean": w(life["energy"].astype(np.float32)).mean(1),
        "cells_visited": coverage,
        "action_entropy": ent,
    }
    for k in life:
        if k.startswith("brain_"):
            out[k] = np.nanmean(w(life[k]), 1)
    return out


def mean_ci95(x: np.ndarray) -> tuple[float, float]:
    """Mean and half-width of a 95% t-interval (n ≥ 2)."""
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    if n < 2:
        return float(x.mean()), float("nan")
    t = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262}.get(n, 1.96)
    return float(x.mean()), float(t * x.std(ddof=1) / np.sqrt(n))
