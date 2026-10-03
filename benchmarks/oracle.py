"""
############################################################################################
#                                                                                          #
#   PRIVILEGED ORACLE  -  NOT AN ORGANISM, NOT A BASELINE, NOT ALLOWED TO TEACH ANYTHING.  #
#                                                                                          #
#   It reads the World directly: the true grid, true food positions/timers, its own pose.  #
#   It plans with BFS on the grid (forbidden for the organism by constitution 2.5).        #
#   Purpose (D03): prove that every benchmark is solvable inside its step budget and give  #
#   an upper bound. Only benchmarks/ may import it. organism/ and baselines/ NEVER do      #
#   (tests/test_boundaries.py, tests/test_benchmarks.py).                                  #
#                                                                                          #
############################################################################################

Knobs (chosen per benchmark by benchmarks/agents.py, never tuned on an organism):
- map_mode "full":     reads world.grid every step (sees blocks the instant they are placed).
- map_mode "learned":  knows only cells it has sensed in its 3x3 neighbourhood; plans as if unknown cells were
                       open (optimistic, D*-Lite style). Its map is kept per layout, so it can show latent learning.
- food_mode "omniscient": every active food is a target, hidden or not, and it knows regrowth timers.
- food_mode "perceived":  food is known only when one of its own rays hits it or it is within eating reach;
                          once known it is remembered (perfect object permanence and place memory) until the
                          oracle stands on the place and finds it empty.
- patience: after finding a remembered place empty, keep searching within 2 cells of it for this many steps
            (what a rat does in a Morris probe trial) before exploring elsewhere.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

import numpy as np

from common.seeding import stream
from world.config import EAT, FORWARD, STAY, T_FOOD, TURN_LEFT, TURN_RIGHT

_DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))
_DIR_K = {(1, 0): 0, (0, 1): 3, (-1, 0): 6, (0, -1): 9}   # heading index in 30-degree units (y points down)


@dataclass
class OracleConfig:
    map_mode: str = "full"          # "full" | "learned"
    food_mode: str = "omniscient"   # "omniscient" | "perceived"
    patience: int = 0
    avoid_hazards: bool = True


class _Mind:
    """Everything the oracle knows about one layout."""

    def __init__(self, shape):
        self.known = -np.ones(shape, dtype=np.int16)          # -1 unknown, 0 floor, >=1 solid
        self.khaz = np.zeros(shape, dtype=bool)
        self.last_visit = np.full(shape, -1e18)
        self.last_sensed = np.full(shape, -1e18)
        self.volatile = np.zeros(shape, dtype=bool)               # cells seen to change (blocks come and go)
        self.pos: dict[tuple[int, int], int] = {}             # cell -> last time food was known there
        self.neg: dict[tuple[int, int], int] = {}             # cell -> last time it was found empty


class Oracle:
    PRIVILEGED = True

    def __init__(self, world=None, cfg: OracleConfig | None = None, seed: int = 0):
        self.cfg = cfg or OracleConfig()
        self._rng = stream(seed, "oracle.wander")
        self.world = None
        if world is not None:
            self.bind(world)

    # ------------------------------------------------------------------ binding / layout identity
    def bind(self, world) -> None:
        self.world = world
        self._minds: dict[bytes, _Mind] = {}
        self._n_events = 0
        self._swaps = -1
        self._moved_t = -1
        self._sync_layout(force=True)

    def _sync_layout(self, force: bool = False) -> None:
        w = self.world
        if force or len(w.events) != self._n_events:
            for e in (w.events if force else w.events[self._n_events:]):
                if e["kind"] in ("place_agent", "swap_layout"):
                    self._moved_t = e["t"]           # the experimenter's hand: things may have changed
            swaps = sum(1 for e in w.events if e["kind"] == "swap_layout")
        else:
            swaps = self._swaps
        self._n_events = len(w.events)
        if force or swaps != self._swaps:
            self._swaps = swaps
            key = w.grid.tobytes() + bytes(w.grid.shape)
            if key not in self._minds:
                self._minds[key] = _Mind(w.grid.shape)
            self.m = self._minds[key]
            self._wander = None
            self._wander_until = -1

    # ------------------------------------------------------------------ perception (privileged but local)
    def _sense(self, obs) -> None:
        w, m, t = self.world, self.m, self.world.t
        cx, cy = int(w.x), int(w.y)
        H, W = w.grid.shape
        if self.cfg.map_mode == "learned":
            y0, y1, x0, x1 = max(cy - 1, 0), min(cy + 2, H), max(cx - 1, 0), min(cx + 2, W)
            seen = w.grid[y0:y1, x0:x1]
            old = m.known[y0:y1, x0:x1]
            m.volatile[y0:y1, x0:x1] |= (old != -1) & (old != seen)
            m.known[y0:y1, x0:x1] = seen
            m.last_sensed[y0:y1, x0:x1] = t
            m.khaz[y0:y1, x0:x1] = w.hazard[y0:y1, x0:x1]
        else:
            m.known[:] = w.grid
            m.khaz[:] = w.hazard
        m.last_visit[cy, cx] = t
        er2 = w.cfg.physics.eat_radius ** 2
        active = np.nonzero(w.food_active)[0]
        if self.cfg.food_mode == "omniscient":
            for k in active:
                m.pos[(int(w.food_x[k]), int(w.food_y[k]))] = t
        else:
            # what its own rays see
            L, s = w.obs_layout, w.cfg.senses
            types = obs[L.ray_type].reshape(s.n_rays, -1)
            hits = np.nonzero(types[:, T_FOOD] > 0.5)[0]
            for i in hits:
                a = w.heading - 0.5 * s.fov + s.fov * i / (s.n_rays - 1)
                d = obs[L.ray_dist][i] * s.max_range + s.food_radius
                hx, hy = w.x + d * math.cos(a), w.y + d * math.sin(a)
                for k in active:
                    if (w.food_x[k] - hx) ** 2 + (w.food_y[k] - hy) ** 2 < 0.5 ** 2:
                        m.pos[(int(w.food_x[k]), int(w.food_y[k]))] = t
            # what is under its feet (hidden food is found by touch/taste)
            for k in active:
                if (w.food_x[k] - w.x) ** 2 + (w.food_y[k] - w.y) ** 2 <= er2:
                    m.pos[(int(w.food_x[k]), int(w.food_y[k]))] = t
        # a remembered place that it is standing on, with nothing there, is refuted
        for c in list(m.pos):
            if (c[0] + 0.5 - w.x) ** 2 + (c[1] + 0.5 - w.y) ** 2 <= 0.45 ** 2:
                if not self._food_at(c):
                    m.neg[c] = t
                    if self.cfg.patience > 0:
                        self._wander_center = c
                        self._wander_until = t + self.cfg.patience
                        self._wander = None

    def _food_at(self, c) -> bool:
        w = self.world
        on = w.food_active
        return bool(np.any(on & (np.floor(w.food_x) == c[0]) & (np.floor(w.food_y) == c[1])))

    # ------------------------------------------------------------------ planning
    def _passable(self) -> np.ndarray:
        m = self.m
        ok = (m.known == 0) | (m.known == -1)
        if self.cfg.map_mode == "learned":
            # a cell known to change is re-checked once per trial: optimistic until sensed again after a hand move
            ok |= m.volatile & (m.last_sensed < self._moved_t)
        if self.cfg.avoid_hazards:
            ok &= ~m.khaz
        return ok

    def _bfs(self, start):
        ok = self._passable()
        H, W = ok.shape
        dist = -np.ones((H, W), dtype=np.int32)
        parent = {}
        sx, sy = start
        dist[sy, sx] = 0
        q = deque([start])
        while q:
            x, y = q.popleft()
            d = dist[y, x] + 1
            for dx, dy in _DIRS:
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and dist[ny, nx] < 0 and ok[ny, nx]:
                    dist[ny, nx] = d
                    parent[(nx, ny)] = (x, y)
                    q.append((nx, ny))
        return dist, parent

    @staticmethod
    def _first_step(parent, start, goal):
        c = goal
        while parent.get(c) != start:
            if c not in parent:
                return None
            c = parent[c]
        return c

    def _choose_goal(self, dist):
        w, m, t = self.world, self.m, self.world.t
        valid = [c for c, tp in m.pos.items() if tp > m.neg.get(c, -1) and dist[c[1], c[0]] >= 0]
        if valid:
            return min(valid, key=lambda c: (dist[c[1], c[0]], -m.pos[c])), "food"
        if self.cfg.patience > 0 and t < self._wander_until:
            cx, cy = self._wander_center
            if self._wander is None or (int(w.x), int(w.y)) == self._wander or dist[self._wander[1], self._wander[0]] < 0:
                H, W = dist.shape
                cand = [(x, y) for x in range(cx - 2, cx + 3) for y in range(cy - 2, cy + 3)
                        if 0 <= x < W and 0 <= y < H and dist[y, x] > 0]
                self._wander = cand[int(self._rng.integers(len(cand)))] if cand else None
            if self._wander is not None:
                return self._wander, "wander"
        if self.cfg.food_mode == "omniscient" and len(w.food_x):
            waiting = np.nonzero(~w.food_active & w.food_respawn & (w.food_timer >= 0))[0]
            if len(waiting):
                k = waiting[np.argmin(w.food_timer[waiting])]
                c = (int(w.food_x[k]), int(w.food_y[k]))
                if dist[c[1], c[0]] >= 0:
                    return c, "wait"
        # explore: the least recently visited reachable cell, nearest first
        reach = dist > 0
        if not reach.any():
            return None, "none"
        lv = np.where(reach, m.last_visit, np.inf)
        oldest = lv.min()
        ys, xs = np.nonzero(reach & (lv == oldest))
        j = int(np.argmin(dist[ys, xs]))
        return (int(xs[j]), int(ys[j])), "explore"

    # ------------------------------------------------------------------ motor
    def _turn_to(self, k_target: int) -> int:
        k = int(round(self.world.heading / self.world.cfg.physics.turn_angle)) % 12
        diff = (k_target - k) % 12
        if diff == 0:
            return FORWARD
        return TURN_RIGHT if diff <= 6 else TURN_LEFT

    def _move_dir(self, dx: int, dy: int) -> int:
        """Move one cell in an axis direction, first centring on the perpendicular axis (corridors are 1 wide)."""
        w = self.world
        fx, fy = w.x - math.floor(w.x), w.y - math.floor(w.y)
        if dx != 0 and abs(fy - 0.5) > 0.25:
            return self._turn_to(_DIR_K[(0, 1 if fy < 0.5 else -1)])
        if dy != 0 and abs(fx - 0.5) > 0.25:
            return self._turn_to(_DIR_K[(1 if fx < 0.5 else -1, 0)])
        return self._turn_to(_DIR_K[(dx, dy)])

    def _centre(self) -> int | None:
        w = self.world
        fx, fy = w.x - math.floor(w.x), w.y - math.floor(w.y)
        if abs(fx - 0.5) > 0.25:
            return self._turn_to(_DIR_K[(1 if fx < 0.5 else -1, 0)])
        if abs(fy - 0.5) > 0.25:
            return self._turn_to(_DIR_K[(0, 1 if fy < 0.5 else -1)])
        return None

    # ------------------------------------------------------------------ act
    def act(self, obs: np.ndarray) -> int:
        if self.world is None:
            raise RuntimeError("Oracle must be bound to a World (it is privileged)")
        self._sync_layout()
        self._sense(obs)
        w = self.world
        er2 = w.cfg.physics.eat_radius ** 2
        if np.any(w.food_active & ((w.food_x - w.x) ** 2 + (w.food_y - w.y) ** 2 <= er2)):
            known_here = self.cfg.food_mode == "omniscient" or any(
                (c[0] + 0.5 - w.x) ** 2 + (c[1] + 0.5 - w.y) ** 2 <= er2 * 1.5 for c in self.m.pos)
            if known_here:
                return EAT
        start = (int(w.x), int(w.y))
        dist, parent = self._bfs(start)
        goal, why = self._choose_goal(dist)
        if goal is None:
            return STAY
        if goal == start:
            a = self._centre()
            if a is not None:
                return a
            return STAY if why in ("wait", "food") else TURN_LEFT
        nxt = self._first_step(parent, start, goal)
        if nxt is None:
            return STAY
        return self._move_dir(nxt[0] - start[0], nxt[1] - start[1])


def optimal_steps(world, start_xyh, goal_cell, budget: int = 2000) -> int:
    """Steps an omniscient, full-map oracle needs from a pose to eat at goal_cell (privileged helper).
    Runs on a deep copy so the real world and life are untouched."""
    import copy
    w = copy.deepcopy(world)
    w.remove_food(None) if len(w.food_x) else None
    w.add_food(goal_cell[0], goal_cell[1], visible=True, respawn=False)
    w.place_agent(*start_xyh)
    o = Oracle(w, OracleConfig("full", "omniscient"))
    obs = w.observe()
    for s in range(1, budget + 1):
        obs, info = w.step(o.act(obs))
        if info["ate"]:
            return s
        if info["fainted"]:
            break
    return budget
