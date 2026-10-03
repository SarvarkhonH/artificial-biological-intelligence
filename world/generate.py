"""Procedural layouts: mazes and open arenas. Pure functions of (config, rng)."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import numpy as np

from .config import N_LANDMARK_COLORS, T_LANDMARK0, WorldConfig


@dataclass
class Layout:
    grid: np.ndarray          # int8 [H, W]; 0 floor, 1 wall, 2..5 landmark walls
    hazard: np.ndarray        # bool [H, W]
    food_cells: np.ndarray    # int [n, 2] as (x, y) cell coordinates

    def copy(self) -> "Layout":
        return Layout(self.grid.copy(), self.hazard.copy(), self.food_cells.copy())


def _odd(n: int) -> int:
    return n if n % 2 == 1 else n + 1


def maze_grid(width: int, height: int, braid: float, rng: np.random.Generator) -> np.ndarray:
    W, H = _odd(max(width, 5)), _odd(max(height, 5))
    g = np.ones((H, W), dtype=np.int8)
    start = (1 + 2 * int(rng.integers((W - 1) // 2)), 1 + 2 * int(rng.integers((H - 1) // 2)))
    g[start[1], start[0]] = 0
    stack = [start]
    dirs = ((2, 0), (-2, 0), (0, 2), (0, -2))
    while stack:
        x, y = stack[-1]
        opts = [(dx, dy) for dx, dy in dirs
                if 0 < x + dx < W - 1 and 0 < y + dy < H - 1 and g[y + dy, x + dx] == 1]
        if not opts:
            stack.pop()
            continue
        dx, dy = opts[int(rng.integers(len(opts)))]
        g[y + dy // 2, x + dx // 2] = 0
        g[y + dy, x + dx] = 0
        stack.append((x + dx, y + dy))
    # Braid: open some dead ends so loops (and detours) exist.
    if braid > 0:
        for y in range(1, H - 1, 2):
            for x in range(1, W - 1, 2):
                walls = [(dx, dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if g[y + dy, x + dx] == 1]
                if len(walls) == 3 and rng.random() < braid:
                    cand = [(dx, dy) for dx, dy in walls if 0 < x + 2 * dx < W - 1 and 0 < y + 2 * dy < H - 1]
                    if cand:
                        dx, dy = cand[int(rng.integers(len(cand)))]
                        g[y + dy, x + dx] = 0
    return g


def arena_grid(width: int, height: int, density: float, rng: np.random.Generator) -> np.ndarray:
    W, H = max(width, 5), max(height, 5)
    g = np.zeros((H, W), dtype=np.int8)
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = 1
    inner = rng.random((H - 2, W - 2)) < density
    g[1:-1, 1:-1][inner] = 1
    return _keep_largest_region(g)


def _keep_largest_region(g: np.ndarray) -> np.ndarray:
    """Fill floor pockets that cannot be reached, so every floor cell is reachable."""
    H, W = g.shape
    label = -np.ones_like(g, dtype=np.int32)
    best, best_size, n = -1, 0, 0
    for y in range(H):
        for x in range(W):
            if g[y, x] == 0 and label[y, x] < 0:
                size, q = 0, deque([(x, y)])
                label[y, x] = n
                while q:
                    cx, cy = q.popleft()
                    size += 1
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if g[ny, nx] == 0 and label[ny, nx] < 0:
                            label[ny, nx] = n
                            q.append((nx, ny))
                if size > best_size:
                    best, best_size = n, size
                n += 1
    g = g.copy()
    g[(g == 0) & (label != best)] = 1
    return g


def floor_cells(grid: np.ndarray) -> np.ndarray:
    ys, xs = np.nonzero(grid == 0)
    return np.stack([xs, ys], axis=1)


def generate(cfg: WorldConfig, rng: np.random.Generator) -> Layout:
    if cfg.kind == "maze":
        grid = maze_grid(cfg.width, cfg.height, cfg.braid, rng)
    elif cfg.kind == "arena":
        grid = arena_grid(cfg.width, cfg.height, cfg.obstacle_density, rng)
    else:
        raise ValueError(f"unknown world kind {cfg.kind!r}")
    H, W = grid.shape
    floor = floor_cells(grid)
    order = rng.permutation(len(floor))
    n_food = min(cfg.n_food, len(floor))
    food = floor[order[:n_food]]
    hz = floor[order[n_food:n_food + cfg.n_hazards]]
    hazard = np.zeros_like(grid, dtype=bool)
    hazard[hz[:, 1], hz[:, 0]] = True
    # Landmarks: sparse colored walls that face open floor (D08).
    if cfg.n_landmarks > 0:
        solid = grid >= 1
        open_nb = np.zeros_like(solid)
        open_nb[1:, :] |= grid[:-1, :] == 0
        open_nb[:-1, :] |= grid[1:, :] == 0
        open_nb[:, 1:] |= grid[:, :-1] == 0
        open_nb[:, :-1] |= grid[:, 1:] == 0
        ys, xs = np.nonzero(solid & open_nb)
        pick = rng.permutation(len(xs))[:cfg.n_landmarks]
        colors = T_LANDMARK0 + rng.integers(0, N_LANDMARK_COLORS, size=len(pick))
        grid[ys[pick], xs[pick]] = colors.astype(np.int8)
    return Layout(grid=grid, hazard=hazard, food_cells=food.astype(np.int64))
