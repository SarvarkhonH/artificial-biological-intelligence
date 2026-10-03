"""Watch the rat live (matplotlib). Two panels: the world from above (privileged, for humans) and
exactly what the organism senses this step (its only reality)."""
from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

from .config import ACTIONS, N_TYPES, TYPE_NAMES
from .env import World

# floor, wall, 4 landmark colors
GRID_CMAP = ListedColormap(["#f4efe6", "#3b3b3b", "#d1495b", "#2e86ab", "#edae49", "#7b5ea7"])
TYPE_COLORS = ["#cccccc", "#3b3b3b", "#d1495b", "#2e86ab", "#edae49", "#7b5ea7", "#3a9d4a", "#e4572e"]


def draw(world: World, obs: np.ndarray, fig=None, history: list[float] | None = None, faints: int = 0):
    if fig is None:
        fig = plt.figure(figsize=(10, 5.2), dpi=90)
    fig.clf()
    ax = fig.add_axes((0.02, 0.05, 0.5, 0.9))
    H, W = world.grid.shape
    ax.imshow(world.grid, cmap=GRID_CMAP, vmin=0, vmax=5, extent=(0, W, H, 0), interpolation="nearest")
    hy, hx = np.nonzero(world.hazard)
    ax.scatter(hx + 0.5, hy + 0.5, s=260, marker="s", c="#e4572e", alpha=0.45, linewidths=0)
    on = world.food_active
    ax.scatter(world.food_x[on], world.food_y[on], s=70, c="#3a9d4a", edgecolors="k", linewidths=0.5, zorder=3)
    ax.scatter(world.food_x[~on], world.food_y[~on], s=40, facecolors="none", edgecolors="#3a9d4a", zorder=3)
    # rays — exactly what the agent sees
    s = world.cfg.senses
    L = world.obs_layout
    dist = obs[L.ray_dist] * s.max_range
    types = obs[L.ray_type].reshape(-1, N_TYPES).argmax(1)
    for i in range(s.n_rays):
        a = world.heading - 0.5 * s.fov + s.fov * i / (s.n_rays - 1)
        ax.plot([world.x, world.x + dist[i] * math.cos(a)], [world.y, world.y + dist[i] * math.sin(a)],
                c=TYPE_COLORS[types[i]], lw=0.7, alpha=0.7)
    ax.add_patch(plt.Circle((world.x, world.y), 0.3, color="#222", zorder=4))
    ax.plot([world.x, world.x + 0.5 * math.cos(world.heading)], [world.y, world.y + 0.5 * math.sin(world.heading)],
            c="w", lw=2, zorder=5)
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(f"world (privileged)   t={world.t}   faints={faints}", fontsize=9)

    # what the organism senses
    a2 = fig.add_axes((0.56, 0.62, 0.42, 0.28))
    near = 1.0 - obs[L.ray_dist]
    a2.bar(np.arange(s.n_rays), near, color=[TYPE_COLORS[t] for t in types], width=1.0)
    a2.set_ylim(0, 1)
    a2.set_xticks([])
    a2.set_yticks([])
    a2.set_title("its eyes: 32 rays, left→right (tall = near)", fontsize=9)
    a3 = fig.add_axes((0.56, 0.36, 0.42, 0.18))
    vals = [obs[L.energy], obs[L.pain], obs[L.smell], obs[L.touch]]
    a3.barh(["energy", "pain", "smell", "touch"], vals, color=["#3a9d4a", "#e4572e", "#7b5ea7", "#555"])
    a3.set_xlim(0, 1)
    a3.tick_params(labelsize=8)
    last = int(np.argmax(obs[L.last_action])) if obs[L.last_action].any() else None
    a3.set_title(f"its body   last action: {ACTIONS[last] if last is not None else '-'}", fontsize=9)
    if history:
        a4 = fig.add_axes((0.56, 0.06, 0.42, 0.2))
        a4.plot(history, c="#3a9d4a", lw=1)
        a4.set_ylim(0, 1)
        a4.set_title("energy over time", fontsize=9)
        a4.tick_params(labelsize=7)
    return fig


def legend_text() -> str:
    return ", ".join(f"{n}={c}" for n, c in zip(TYPE_NAMES, TYPE_COLORS))
