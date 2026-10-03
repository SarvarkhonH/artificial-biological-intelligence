"""The world the organism lives in.

    world = World(WorldConfig(), seed=0)
    obs = world.observe()
    obs, info = world.step(action)

`obs` is the ONLY thing an agent may read (egocentric senses, §2.4).
There is no reward (D01): drives are computed inside the organism from interoception.
`info` and every attribute of World are privileged — for metrics, rendering and benchmarks only.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from common.seeding import stream

from . import raycast
from .config import (EAT, FORWARD, N_ACTIONS, N_TYPES, T_FOOD, T_HAZARD, TURN_LEFT, TURN_RIGHT,
                     WorldConfig)
from .generate import Layout, floor_cells, generate


@dataclass(frozen=True)
class ObsLayout:
    """Where each sense lives in the flat observation vector."""
    n_rays: int

    @property
    def ray_dist(self) -> slice:          # distance / max_range, 1.0 = nothing seen
        return slice(0, self.n_rays)

    @property
    def ray_type(self) -> slice:          # one-hot [n_rays, N_TYPES], flattened row-major
        return slice(self.n_rays, self.n_rays * (1 + N_TYPES))

    @property
    def smell(self) -> int:
        return self.n_rays * (1 + N_TYPES)

    @property
    def touch(self) -> int:
        return self.smell + 1

    @property
    def energy(self) -> int:
        return self.smell + 2

    @property
    def pain(self) -> int:
        return self.smell + 3

    @property
    def last_action(self) -> slice:       # efference copy, one-hot
        return slice(self.smell + 4, self.smell + 4 + N_ACTIONS)

    @property
    def size(self) -> int:
        return self.smell + 4 + N_ACTIONS


class World:
    def __init__(self, config: WorldConfig | None = None, seed: int = 0, layout: Layout | None = None):
        raycast.warmup()
        self.cfg = config or WorldConfig()
        self.seed = seed
        self.obs_layout = ObsLayout(self.cfg.senses.n_rays)
        self._rng = stream(seed, "world.dynamics")
        self.t = 0
        self.events: list[dict] = []   # interventions, with time (Mind Observatory, D13)
        self.stats = dict(faints=0, food_eaten=0, bumps=0, hazard_steps=0, eat_misses=0)
        self._dist = np.zeros(self.cfg.senses.n_rays)
        self._type = np.zeros(self.cfg.senses.n_rays, dtype=np.int8)
        self._obs = np.zeros(self.obs_layout.size, dtype=np.float32)
        self.load_layout(layout if layout is not None else generate(self.cfg, stream(seed, "world.layout")))
        self.energy = self.cfg.physics.start_energy
        self.pain = 0.0
        self.touch = 0.0
        self.last_action = -1
        self.place_agent_random()
        self.events.clear()

    # ------------------------------------------------------------------ layout
    def load_layout(self, layout: Layout) -> None:
        self.grid = np.ascontiguousarray(layout.grid, dtype=np.int8)
        self.hazard = np.ascontiguousarray(layout.hazard, dtype=bool)
        fc = np.asarray(layout.food_cells, dtype=np.float64).reshape(-1, 2)
        self.food_x = fc[:, 0] + 0.5
        self.food_y = fc[:, 1] + 0.5
        n = len(fc)
        self.food_active = np.ones(n, dtype=bool)
        self.food_visible = np.ones(n, dtype=bool)
        self.food_respawn = np.ones(n, dtype=bool)
        self.food_timer = np.zeros(n, dtype=np.int64)
        hy, hx = np.nonzero(self.hazard)
        self.haz_x = hx.astype(np.float64) + 0.5
        self.haz_y = hy.astype(np.float64) + 0.5
        self._floor = floor_cells(self.grid)
        self._safe_floor = self._floor[~self.hazard[self._floor[:, 1], self._floor[:, 0]]]

    def layout(self) -> Layout:
        fc = np.stack([np.floor(self.food_x), np.floor(self.food_y)], axis=1).astype(np.int64)
        return Layout(self.grid.copy(), self.hazard.copy(), fc)

    # ------------------------------------------------------------------ senses
    def observe(self) -> np.ndarray:
        s = self.cfg.senses
        L = self.obs_layout
        vis = self.food_active & self.food_visible
        raycast.cast_rays(self.grid, self.x, self.y, self.heading, s.n_rays, s.fov, s.max_range,
                          self.food_x, self.food_y, vis, s.food_radius,
                          self.haz_x, self.haz_y, s.hazard_radius, T_FOOD, T_HAZARD,
                          self._dist, self._type)
        o = self._obs
        o[:] = 0.0
        o[L.ray_dist] = self._dist / s.max_range
        onehot = o[L.ray_type].reshape(s.n_rays, N_TYPES)
        onehot[np.arange(s.n_rays), self._type] = 1.0
        o[L.ray_type] = onehot.ravel()
        o[L.smell] = self._smell() if s.smell_enabled else 0.0
        o[L.touch] = self.touch
        o[L.energy] = self.energy
        o[L.pain] = min(self.pain, 1.0)
        if self.last_action >= 0:
            o[L.last_action.start + self.last_action] = 1.0
        return o.copy()

    def _smell(self) -> float:
        s = self.cfg.senses
        on = self.food_active
        if on.any():
            d2 = (self.food_x[on] - self.x) ** 2 + (self.food_y[on] - self.y) ** 2
            v = s.smell_gain * float(np.exp(-d2 / (2 * s.smell_sigma ** 2)).sum())
        else:
            v = 0.0
        v += s.smell_noise * float(self._rng.standard_normal())
        return min(max(v, 0.0), 1.0)

    # ------------------------------------------------------------------ dynamics
    def step(self, action: int) -> tuple[np.ndarray, dict]:
        p = self.cfg.physics
        a = int(action)
        if not 0 <= a < N_ACTIONS:
            raise ValueError(f"action {a} out of range")
        self.t += 1
        pain = 0.0
        touch = 0.0
        ate = False
        e = self.energy - p.base_decay
        if a == FORWARD:
            e -= p.move_cost
            nx = self.x + p.step_size * math.cos(self.heading)
            ny = self.y + p.step_size * math.sin(self.heading)
            if raycast.collides(self.grid, nx, ny, p.body_radius):
                touch = 1.0
                pain += p.bump_pain
                self.stats["bumps"] += 1
            else:
                self.x, self.y = nx, ny
        elif a == TURN_LEFT:
            e -= p.turn_cost
            self.heading = (self.heading - p.turn_angle) % (2 * math.pi)
        elif a == TURN_RIGHT:
            e -= p.turn_cost
            self.heading = (self.heading + p.turn_angle) % (2 * math.pi)
        elif a == EAT:
            k = self._food_in_reach()
            if k >= 0:
                e = min(1.0, e + p.food_value)
                self.food_active[k] = False
                self.food_timer[k] = p.respawn_delay
                self.stats["food_eaten"] += 1
                ate = True
            else:
                self.stats["eat_misses"] += 1
        on_hazard = bool(self.hazard[int(self.y), int(self.x)])
        if on_hazard:
            pain += p.hazard_pain
            e -= p.hazard_energy
            self.stats["hazard_steps"] += 1
        # food regrows where it was
        waiting = ~self.food_active & self.food_respawn & (self.food_timer >= 0)
        if waiting.any():
            self.food_timer[waiting] -= 1
            self.food_active[waiting & (self.food_timer <= 0)] = True
        fainted = False
        if e <= 0.0:
            fainted = True
            self.stats["faints"] += 1
            self.place_agent_random(log=False)
            e = p.faint_energy
            pain = max(pain, p.faint_pain)
        self.energy = min(max(e, 0.0), 1.0)
        self.pain = pain
        self.touch = touch
        self.last_action = a
        obs = self.observe()
        info = {"t": self.t, "ate": ate, "fainted": fainted, "bumped": touch > 0, "hurt": on_hazard,
                "x": self.x, "y": self.y, "heading": self.heading}
        return obs, info

    def _food_in_reach(self) -> int:
        on = np.nonzero(self.food_active)[0]
        if len(on) == 0:
            return -1
        d2 = (self.food_x[on] - self.x) ** 2 + (self.food_y[on] - self.y) ** 2
        j = int(np.argmin(d2))
        return int(on[j]) if d2[j] <= self.cfg.physics.eat_radius ** 2 else -1

    # ------------------------------------------------------------------ interventions (§3 hooks)
    def _log(self, kind: str, **kw) -> None:
        self.events.append({"t": self.t, "kind": kind, **kw})

    def place_agent(self, x: float, y: float, heading: float) -> None:
        """The experimenter's hand (D05). The agent is not told it was moved."""
        if raycast.collides(self.grid, x, y, self.cfg.physics.body_radius):
            raise ValueError(f"cannot place agent inside a wall at ({x:.2f}, {y:.2f})")
        self.x, self.y, self.heading = float(x), float(y), float(heading) % (2 * math.pi)
        self._log("place_agent", x=self.x, y=self.y, heading=self.heading)

    def place_agent_random(self, log: bool = True) -> None:
        cells = self._safe_floor if len(self._safe_floor) else self._floor
        cx, cy = cells[int(self._rng.integers(len(cells)))]
        k = int(self._rng.integers(round(2 * math.pi / self.cfg.physics.turn_angle)))
        self.x, self.y = cx + 0.5, cy + 0.5
        self.heading = (k * self.cfg.physics.turn_angle) % (2 * math.pi)
        if log:
            self._log("place_agent_random", x=self.x, y=self.y, heading=self.heading)

    def move_food(self, i: int, cell_x: int, cell_y: int) -> None:
        if self.grid[cell_y, cell_x] != 0:
            raise ValueError("food must be on floor")
        self.food_x[i], self.food_y[i] = cell_x + 0.5, cell_y + 0.5
        self._log("move_food", i=i, cell=(cell_x, cell_y))

    def add_food(self, cell_x: int, cell_y: int, visible: bool = True, respawn: bool = True) -> int:
        if self.grid[cell_y, cell_x] != 0:
            raise ValueError("food must be on floor")
        self.food_x = np.append(self.food_x, cell_x + 0.5)
        self.food_y = np.append(self.food_y, cell_y + 0.5)
        self.food_active = np.append(self.food_active, True)
        self.food_visible = np.append(self.food_visible, visible)
        self.food_respawn = np.append(self.food_respawn, respawn)
        self.food_timer = np.append(self.food_timer, 0)
        self._log("add_food", i=len(self.food_x) - 1, cell=(cell_x, cell_y), visible=visible)
        return len(self.food_x) - 1

    def remove_food(self, i: int | None = None) -> None:
        """Remove one food source (or all, i=None) for good — the probe trial."""
        idx = np.arange(len(self.food_x)) if i is None else np.array([i])
        keep = np.ones(len(self.food_x), dtype=bool)
        keep[idx] = False
        for name in ("food_x", "food_y", "food_active", "food_visible", "food_respawn", "food_timer"):
            setattr(self, name, getattr(self, name)[keep])
        self._log("remove_food", i=i)

    def set_food_visible(self, i: int, visible: bool) -> None:
        """Hidden platform (water maze): food exists, can be eaten, but is not seen."""
        self.food_visible[i] = visible
        self._log("set_food_visible", i=i, visible=visible)

    def set_respawn(self, delay: int) -> None:
        """delay < 0 → eaten food never comes back."""
        self.cfg.physics.respawn_delay = int(delay)
        self._log("set_respawn", delay=delay)

    def set_cell(self, cell_x: int, cell_y: int, value: int) -> None:
        """Block (1) or open (0) a corridor, or paint a landmark (2..5)."""
        H, W = self.grid.shape
        if not (0 < cell_x < W - 1 and 0 < cell_y < H - 1):
            raise ValueError("border walls are permanent")
        if value >= 1 and int(self.x) == cell_x and int(self.y) == cell_y:
            raise ValueError("cannot wall in the agent")
        self.grid[cell_y, cell_x] = value
        self._floor = floor_cells(self.grid)
        self._safe_floor = self._floor[~self.hazard[self._floor[:, 1], self._floor[:, 0]]]
        self._log("set_cell", cell=(cell_x, cell_y), value=value)

    def swap_layout(self, config: WorldConfig | None = None, seed: int | None = None,
                    layout: Layout | None = None) -> None:
        """New maze, same organism. The agent keeps its energy; it is placed at random."""
        if config is not None:
            config.senses = self.cfg.senses
            self.cfg = config
        if layout is None:
            layout = generate(self.cfg, stream(self.seed if seed is None else seed, "world.layout"))
        self.load_layout(layout)
        self.place_agent_random(log=False)
        self._log("swap_layout", seed=seed)
