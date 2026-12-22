"""Map-building creature (research/PROTOCOL_PREDICT_FIRST.md). No reward is needed to learn the map.

What it has, and the animal counterpart:
- path integration: it counts its own steps and turns (efference copy + touch), like head-direction / grid cells;
- place memory: at each new place it looks around once and stores what it saw, per heading;
- a map: which place leads to which, learned from its own moves (a link is made when a move succeeds);
- re-finding itself: after a faint it wakes somewhere unknown, looks around, lines itself up with the walls, and
  when two places in a row match stored ones it joins the new piece of map to the old one;
- food memory: where it saw or ate food; when hungry it walks the map to the site eaten longest ago.
Senses used: the observation only (vision, touch, energy, pain). Never the world's `info`.
Rate/symbol level, not spiking neurons: stated limit.
"""
from __future__ import annotations

import math
import warnings
from collections import deque

import numpy as np

from world.config import EAT, FORWARD, N_TYPES, STAY, T_FOOD, TURN_LEFT, TURN_RIGHT

STEP, MAX_RANGE, FOV = 0.4, 10.0, 2 * math.pi / 3
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))
UNKNOWN, OPEN, BLOCKED = 0, 1, 2
STABLE = (1, 2, 3, 4, 5, 7)                    # wall, landmarks, hazard: things that stay put
TAU = 1e-6       # a place matches only if the look-around is the same view from the same spot (see _is_anchor)
HUNGRY = 0.7


def rot(v, q):
    x, y = v
    for _ in range(q % 4):
        x, y = -y, x
    return x, y


def looks_here(n) -> bool:
    """Where a look-around is taken: cell centres on this life's lattice (every 5th step both ways) and the places
    next to them. A step is 0.4 of a cell, so a life that wakes at another cell centre shares the lattice of an
    older map only when the two centres are an even number of cells apart; then views match exactly."""
    a, b = n[0] % 5, n[1] % 5
    return (a == 0 and b == 0) or (a in (1, 4) and b == 0) or (a == 0 and b in (1, 4))


class Frag:
    """One piece of map in its own frame."""

    def __init__(self):
        self.pano, self.edge, self.haz, self.food, self.last = {}, {}, set(), {}, {}

    def node(self, n):
        self.edge.setdefault(n, [UNKNOWN] * 4)


class MapAgent:
    def __init__(self, L, seed: int = 0, learn: bool = True):
        self.L, self.rng = L, np.random.default_rng(seed)
        self.frags: list[Frag] = []
        self.t, self.prev_energy, self.last = 0, None, None
        self.stats = dict(lives=0, merges=0, rejected=0, panos=0)
        self._new_life()

    # ------------------------------------------------------------------ senses -> features
    def _feat(self, obs):
        L = self.L
        ty = obs[L.ray_type].reshape(-1, N_TYPES)
        f = np.concatenate([obs[L.ray_dist][:, None], 0.3 * ty[:, STABLE]], axis=1)
        f[ty[:, T_FOOD] > 0] = np.nan                       # food comes and goes: not part of the place
        return f.ravel()

    def _wall_points(self, buf):
        pts = []
        for h, v in buf.items():
            v = v.reshape(-1, 1 + len(STABLE))
            ok = ~np.isnan(v[:, 0]) & (v[:, 1:6].sum(1) > 0)   # walls and landmarks only
            k = np.nonzero(ok)[0]
            a = h * math.pi / 6 - FOV / 2 + FOV * k / (len(v) - 1)
            d = v[k, 0] * MAX_RANGE
            pts.append(np.stack([d * np.cos(a), d * np.sin(a)], 1))
        return np.concatenate(pts)

    def _align(self, buf) -> int:
        """Which of the 3 possible turns lines the body up with the walls (valid at a cell centre: wall faces
        then lie at half-integer distances along the true axes)."""
        p = self._wall_points(buf)
        best = None
        for a in range(3):
            c, s = math.cos(-a * math.pi / 6), math.sin(-a * math.pi / 6)
            x, y = p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c
            e = np.minimum(np.abs((x - 0.5) - np.round(x - 0.5)), np.abs((y - 0.5) - np.round(y - 0.5))).mean()
            if best is None or e < best[0]:
                best = (e, a)
        return best[1]

    # ------------------------------------------------------------------ lives and fragments
    def _new_life(self):
        self.cur = Frag()
        self.frags.append(self.cur)
        self.pos, self.hi = (0, 0), 0
        self.cur.node(self.pos)
        self.queue, self.pending, self.force, self.checking = deque(), None, None, False
        self.mode, self.buf, self.aligned = "pano", {}, False
        self.stats["lives"] += 1

    @staticmethod
    def _dist(a, b):
        d = (a - b) ** 2
        return float(np.nanmean(d)) if np.isfinite(d).any() else 9.0

    def _stack(self, pano, q):
        """pano dict {heading: feat} -> array (12, F) as seen from a frame turned by q quarter turns."""
        return np.stack([pano[(h + 3 * q) % 12] for h in range(12)])

    def _match(self, pano):
        mine = np.stack([pano[h] for h in range(12)])
        best = None
        for fr in self.frags:
            if fr is self.cur or not fr.pano:
                continue
            keys = list(fr.pano)
            for q in range(4):
                M = np.stack([self._stack(fr.pano[k], q) for k in keys])
                d = np.nanmean((M - mine[None]) ** 2, axis=(1, 2))
                d = np.where(np.isnan(d), np.inf, d)             # standing inside food: nothing of the place seen
                j = int(np.argmin(d))
                if best is None or d[j] < best[0]:
                    best = (float(d[j]), fr, keys[j], q)
        return best

    def _after_pano(self):
        if not self.aligned:                                 # life start: line up with the walls first
            a = self._align(self.buf)
            self.buf = {(h - a) % 12: v for h, v in self.buf.items()}
            self.hi = (self.hi - a) % 12
            self.aligned = True
        self.cur.pano[self.pos] = dict(self.buf)
        self.stats["panos"] += 1
        pano = self.cur.pano[self.pos]
        if self.pending is not None:                         # second look: does the proposed join hold?
            fr, q, t, first = self.pending
            if fr not in self.frags:
                self.pending = None
            elif self.pos != first:
                pr = rot(self.pos, q)
                pr = (pr[0] + t[0], pr[1] + t[1])
                if pr in fr.pano:
                    mine = np.stack([pano[h] for h in range(12)])
                    if self._dist(self._stack(fr.pano[pr], q), mine) < TAU:
                        self._merge(fr, q, t)
                    else:
                        self.stats["rejected"] += 1
                    self.pending, self.force, self.checking = None, None, False
        if self.pending is None and len(self.frags) > 1:
            m = self._match(pano)
            if m is not None and m[0] < TAU:
                _, fr, node, q = m
                pr = rot(self.pos, q)
                self.pending = (fr, q, (node[0] - pr[0], node[1] - pr[1]), self.pos)

    def _merge(self, fr, q, t):
        cur = self.cur
        tr = lambda n: (rot(n, q)[0] + t[0], rot(n, q)[1] + t[1])
        for n, e in cur.edge.items():
            m = tr(n)
            fr.node(m)
            for d in range(4):
                if e[d] != UNKNOWN:
                    fr.edge[m][(d + q) % 4] = e[d]
        for n, p in cur.pano.items():
            fr.pano.setdefault(tr(n), {(h + 3 * q) % 12: v for h, v in p.items()})
        fr.haz |= {tr(n) for n in cur.haz}
        for n, v in cur.last.items():
            fr.last[tr(n)] = max(v, fr.last.get(tr(n), 0))
        for n, v in cur.food.items():
            fr.food.setdefault(tr(n), v)
        self.frags.remove(cur)
        self.cur, self.pos, self.hi = fr, tr(self.pos), (self.hi + 3 * q) % 12
        self.force, self.checking = None, False
        self.queue.clear()
        self.stats["merges"] += 1

    # ------------------------------------------------------------------ acting
    def _see_food(self, obs):
        L = self.L
        ty = obs[L.ray_type].reshape(-1, N_TYPES)
        k = np.nonzero(ty[:, T_FOOD] > 0)[0]
        if len(k) == 0 or not self.aligned:
            return
        j = k[len(k) // 2]
        a = self.hi * math.pi / 6 - FOV / 2 + FOV * j / (len(ty) - 1)
        d = obs[L.ray_dist][j] * MAX_RANGE + 0.25
        n = (round(self.pos[0] + d * math.cos(a) / STEP), round(self.pos[1] + d * math.sin(a) / STEP))
        if not any(abs(n[0] - m[0]) <= 2 and abs(n[1] - m[1]) <= 2 for m in self.cur.food):
            self.cur.food[n] = -1                             # seen, never eaten

    def _integrate(self, obs):
        L, a = self.L, self.last
        e, pain = float(obs[L.energy]), float(obs[L.pain])
        if self.prev_energy is not None and self.prev_energy < 0.25 and abs(e - 0.3) < 1e-6 and pain >= 1.0:
            if not self.cur.pano:                             # nothing learned in that life: drop the piece
                self.frags.remove(self.cur)
            self._new_life()
        elif a == FORWARD:
            q = self.hi // 3
            if obs[L.touch] > 0:
                self.cur.edge[self.pos][q] = BLOCKED
                self.queue.clear()
                if self.checking:                             # the old map said this way was open: wrong match
                    self.pending, self.force, self.checking = None, None, False
                    self.stats["rejected"] += 1
            else:
                self.cur.edge[self.pos][q] = OPEN
                self.pos = (self.pos[0] + DIRS[q][0], self.pos[1] + DIRS[q][1])
                self.cur.node(self.pos)
                self.cur.edge[self.pos][(q + 2) % 4] = OPEN
                if pain >= 1.0:
                    self.cur.haz.add(self.pos)
                    self.queue.clear()
        elif a == TURN_RIGHT:
            self.hi = (self.hi + 1) % 12
        elif a == TURN_LEFT:
            self.hi = (self.hi - 1) % 12
        elif a == EAT:
            if e - self.prev_energy > 0.1:
                self.cur.food[self.pos] = self.t
            elif self.cur.food.get(self.pos, 0) == -1:
                del self.cur.food[self.pos]                   # looked like food from afar; nothing here
            else:
                self.cur.food[self.pos] = self.t              # eaten before: it is regrowing
        self.prev_energy = e

    def _path(self, goal_fn):
        """Breadth-first over known open links; hazard places are entered only as a goal."""
        fr, seen, dq = self.cur, {self.pos: None}, deque([self.pos])
        while dq:
            n = dq.popleft()
            if n != self.pos and goal_fn(n):
                path = []
                while seen[n] is not None:
                    n, d = seen[n]
                    path.append(d)
                return path[::-1]
            for d in range(4):
                m = (n[0] + DIRS[d][0], n[1] + DIRS[d][1])
                if fr.edge[n][d] == OPEN and m in fr.edge and m not in seen and m not in fr.haz:
                    seen[m] = (n, d)
                    dq.append(m)
        return None

    def _check_walk(self):
        fr, q, t, first = self.pending
        if fr not in self.frags:
            self.pending = None
            return None
        tr = lambda n: (rot(n, q)[0] + t[0], rot(n, q)[1] + t[1])
        start, avoid = tr(self.pos), tr(first)
        if start not in fr.edge:
            return None
        seen, dq = {start: None}, deque([start])
        while dq:
            n = dq.popleft()
            if n != start and n != avoid and n in fr.pano:
                path = []
                m = n
                while seen[m] is not None:
                    m, d = seen[m]
                    path.append((d - q) % 4)                  # the old map's direction, in this life's frame
                inv = rot((n[0] - t[0], n[1] - t[1]), -q)
                self.force = inv
                return self._walk(path[::-1])
            for d in range(4):
                m = (n[0] + DIRS[d][0], n[1] + DIRS[d][1])
                if fr.edge[n][d] == OPEN and m in fr.edge and m not in seen and m not in fr.haz:
                    seen[m] = (n, d)
                    dq.append(m)
        return None

    def _face(self, d):
        k = (3 * d - self.hi) % 12
        return [TURN_RIGHT] * k if k <= 6 else [TURN_LEFT] * (12 - k)

    def _walk(self, path):
        h, out = self.hi, []
        for d in path:
            k = (3 * d - h) % 12
            out += [TURN_RIGHT] * k if k <= 6 else [TURN_LEFT] * (12 - k)
            out.append(FORWARD)
            h = 3 * d
        return out

    def _decide(self, energy):
        fr = self.cur
        if self.pos not in fr.pano and (looks_here(self.pos) or self.pos == self.force):
            self.mode, self.buf = "pano", {}
            return
        if self.pending is not None and not self.checking:    # "if I am where I think, 2 steps on I should see X"
            walk = self._check_walk()
            if walk:
                self.checking = True
                self.queue.extend(walk)
                return
        if energy < HUNGRY and fr.food:
            if self.pos in fr.food and fr.food[self.pos] < self.t - 12:
                self.queue.append(EAT)
                return
            sites = sorted(fr.food, key=lambda n: fr.food[n])
            p = self._path(lambda n: n == sites[0])
            if p:
                self.queue.extend(self._walk(p))
                return
        unknown = [d for d in range(4) if fr.edge[self.pos][d] == UNKNOWN]
        if unknown:
            d = unknown[int(self.rng.integers(len(unknown)))]
            self.queue.extend(self._face(d) + [FORWARD])
            return
        p = self._path(lambda n: UNKNOWN in fr.edge[n])
        if p:
            self.queue.extend(self._walk(p))
        elif energy < HUNGRY:                                 # map known, hungry, no food in reach: search it,
            old = min((n for n in fr.edge if n not in fr.haz), key=lambda n: fr.last.get(n, 0))   # oldest first
            p = self._path(lambda n: n == old)
            self.queue.extend(self._walk(p) if p else [STAY])
        else:
            self.queue.append(STAY)

    def act(self, obs) -> int:
        self.t += 1
        self._integrate(obs)
        self.cur.last[self.pos] = self.t
        if self.mode != "pano":
            self._see_food(obs)
            if not self.queue:
                self._decide(float(obs[self.L.energy]))
        if self.mode == "pano":                               # look around: one view per heading
            self.buf[self.hi] = self._feat(obs)
            if len(self.buf) == 12:
                self.mode = "move"
                with np.errstate(all="ignore"), warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    self._after_pano()
            self.last = TURN_RIGHT                            # the 12th turn brings the starting heading back
            return self.last
        self.last = self.queue.popleft() if self.queue else STAY
        return self.last

    def picked_up(self):
        """The experimenter moved the animal: it knows (as a carried rat does) and starts a new piece of map."""
        if not self.cur.pano:
            self.frags.remove(self.cur)
        self._new_life()

    def report(self) -> dict:
        big = max(self.frags, key=lambda f: len(f.edge))
        return dict(self.stats, pieces=len(self.frags), places=len(big.edge), looked=len(big.pano),
                    food_sites=len(big.food))
