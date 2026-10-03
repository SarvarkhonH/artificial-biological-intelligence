"""Hot loops: egocentric ray-casting and body collision (numba, D10)."""
from __future__ import annotations

import math

import numpy as np
from numba import njit


@njit(cache=True)
def cast_rays(grid, px, py, heading, n_rays, fov, max_range,
              food_x, food_y, food_on, food_r,
              haz_x, haz_y, haz_r, t_food, t_hazard,
              out_dist, out_type):
    """For each ray: distance to the first thing hit and its type.

    grid[y, x] >= 1 is solid; its value is the type seen (1 wall, 2..5 landmarks).
    Food and hazards are non-blocking discs drawn on top (they occlude what is behind them).
    """
    H, W = grid.shape
    for i in range(n_rays):
        if n_rays == 1:
            a = heading
        else:
            a = heading - 0.5 * fov + fov * i / (n_rays - 1)
        dx = math.cos(a)
        dy = math.sin(a)
        # --- DDA through the grid ---
        mx = int(math.floor(px))
        my = int(math.floor(py))
        ddx = abs(1.0 / dx) if dx != 0.0 else 1e30
        ddy = abs(1.0 / dy) if dy != 0.0 else 1e30
        if dx < 0:
            sx = -1
            side_x = (px - mx) * ddx
        else:
            sx = 1
            side_x = (mx + 1.0 - px) * ddx
        if dy < 0:
            sy = -1
            side_y = (py - my) * ddy
        else:
            sy = 1
            side_y = (my + 1.0 - py) * ddy
        hit_t = max_range
        hit_type = 0
        while True:
            if side_x < side_y:
                t = side_x
                side_x += ddx
                mx += sx
            else:
                t = side_y
                side_y += ddy
                my += sy
            if t > max_range:
                break
            if mx < 0 or my < 0 or mx >= W or my >= H:
                hit_t = t
                hit_type = 1
                break
            c = grid[my, mx]
            if c >= 1:
                hit_t = t
                hit_type = c
                break
        # --- discs (food, hazards) ---
        for k in range(food_x.shape[0]):
            if not food_on[k]:
                continue
            ox = food_x[k] - px
            oy = food_y[k] - py
            b = ox * dx + oy * dy
            c2 = ox * ox + oy * oy - food_r * food_r
            if c2 > 0.0 and b <= 0.0:
                continue
            disc = b * b - c2
            if disc < 0.0:
                continue
            tt = b - math.sqrt(disc)
            if tt < 0.0:
                tt = 0.0
            if tt < hit_t:
                hit_t = tt
                hit_type = t_food
        for k in range(haz_x.shape[0]):
            ox = haz_x[k] - px
            oy = haz_y[k] - py
            b = ox * dx + oy * dy
            c2 = ox * ox + oy * oy - haz_r * haz_r
            if c2 > 0.0 and b <= 0.0:
                continue
            disc = b * b - c2
            if disc < 0.0:
                continue
            tt = b - math.sqrt(disc)
            if tt < 0.0:
                tt = 0.0
            if tt < hit_t:
                hit_t = tt
                hit_type = t_hazard
        out_dist[i] = hit_t
        out_type[i] = hit_type


@njit(cache=True)
def collides(grid, x, y, r):
    """True if a body of half-size r at (x, y) overlaps any solid cell."""
    H, W = grid.shape
    for ox in (-r, r):
        for oy in (-r, r):
            cx = int(math.floor(x + ox))
            cy = int(math.floor(y + oy))
            if cx < 0 or cy < 0 or cx >= W or cy >= H:
                return True
            if grid[cy, cx] >= 1:
                return True
    return False


def warmup() -> None:
    """Compile once so the first real step is not slow."""
    g = np.ones((3, 3), dtype=np.int8)
    g[1, 1] = 0
    e = np.zeros(0)
    d = np.zeros(2)
    t = np.zeros(2, dtype=np.int8)
    cast_rays(g, 1.5, 1.5, 0.0, 2, 1.0, 5.0, e, e, np.zeros(0, dtype=np.bool_), 0.2,
              e, e, 0.4, 6, 7, d, t)
    collides(g, 1.5, 1.5, 0.2)
