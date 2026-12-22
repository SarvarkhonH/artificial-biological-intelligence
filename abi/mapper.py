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


# ---------------------------------------------------------------------- registration of maps on different lattices
# Every life starts at a cell centre and lines up with the walls, so two map frames differ by a quarter turn and a
# whole number of cells. What a look-around saw is turned into a cell map (free / wall / coloured wall), the cell
# maps of two pieces are laid over each other in every such way, and the pieces are registered when one way fits
# clearly best. Uses only what was seen.
GH, FN = 15, 64                  # cell maps cover -GH..GH cells around the frame's first cell; FN: FFT size
GN = 2 * GH + 1
REG_W = np.array([1.0, 1.0, 3.0, 3.0, 3.0, 3.0])   # weight of an agreeing cell: free, plain wall, 4 colours
REG_CONF_W, REG_MIN_AGREE, REG_MARGIN, REG_MAX_CONF = 3.0, 30.0, 24.0, 0.5


def cell_votes(pano, node):
    """One look-around {heading: feat} taken at lattice node `node` -> (cells, classes), cells in the frame's cell
    grid, class 0 = free floor the ray crossed, 1 = wall, 2..5 = coloured wall. Also the share of wall hits that
    lie on a grid line (low if the frame is not lined up with the walls)."""
    p0 = np.array(node, float) * STEP
    ts = np.arange(0.0, MAX_RANGE, 0.2)
    cells, cls, on_line, n_hit = [], [], 0, 0
    for h, v in pano.items():
        v = v.reshape(-1, 1 + len(STABLE))
        ok = ~np.isnan(v[:, 0]) & (v[:, 0] < 1.0)
        k = np.nonzero(ok)[0]
        if len(k) == 0:
            continue
        a = h * math.pi / 6 - FOV / 2 + FOV * k / (len(v) - 1)
        u = np.stack([np.cos(a), np.sin(a)], 1)
        d = v[k, 0] * MAX_RANGE
        m = ts[None, :] < d[:, None] - 0.05                  # floor the ray crossed before it hit something
        pts = p0 + ts[None, :, None] * u[:, None, :]
        fc = np.round(pts[m]).astype(int)
        cells.append(fc)
        cls.append(np.zeros(len(fc), int))
        hit = v[k, 1:6].sum(1) > 0                           # walls and coloured walls
        hp, hu, kind = p0 + d[hit, None] * u[hit], u[hit], v[k][hit, 1:6].argmax(1) + 1
        g = np.abs((hp - 0.5) - np.round(hp - 0.5)) < 1e-4   # which axis of the hit lies on a grid line
        one = g[:, 0] ^ g[:, 1]                              # a face (not a corner, not off the grid)
        n_hit += len(g)
        on_line += int(g.any(1).sum())
        ax = np.where(g[one, 0], 0, 1)
        wc = hp[one].copy()
        r = np.arange(len(wc))
        wc[r, ax] += 0.5 * np.sign(hu[one][r, ax])
        cells.append(np.round(wc).astype(int))
        cls.append(kind[one])
    if not cells:
        return np.zeros((0, 2), int), np.zeros(0, int), 0.0
    return np.concatenate(cells), np.concatenate(cls), on_line / max(n_hit, 1)


def move_grid(V, q, k):
    """Vote grid (C, GN, GN) seen from a frame where cell c becomes rot(c, q) + k. Cells that leave the grid are lost."""
    x, y = np.meshgrid(np.arange(-GH, GH + 1), np.arange(-GH, GH + 1), indexing="ij")
    x2, y2 = x, y
    for _ in range(q % 4):
        x2, y2 = -y2, x2
    x2, y2 = x2 + k[0], y2 + k[1]
    ok = (np.abs(x2) <= GH) & (np.abs(y2) <= GH)
    out = np.zeros_like(V)
    out[:, x2[ok] + GH, y2[ok] + GH] = V[:, x[ok] + GH, y[ok] + GH]
    return out


def classes(V):
    """Votes (6, GN, GN) -> six 0/1 maps that do not overlap: free, plain wall, colour 0..3."""
    wall_any = V[1:].sum(0)
    free, wall = V[0] > wall_any, wall_any > V[0]
    col = wall & (V[2:].sum(0) > V[1])
    ci = V[2:].argmax(0)
    return np.stack([free, wall & ~col] + [col & (ci == c) for c in range(4)]).astype(float)


def register(VA, VB):
    """Best way to lay cell map B over cell map A: B's cell c is A's cell rot(c, q) + k. Returns a dict with q, k,
    agree (weighted agreeing cells), conflict (cells known in both that differ), score and the runner-up's score."""
    A = classes(VA)
    FA = np.fft.rfft2(A, s=(FN, FN))
    FAs = np.fft.rfft2(A.sum(0), s=(FN, FN))
    idx = np.arange(-2 * GH, 2 * GH + 1) % FN
    S = np.empty((4, len(idx), len(idx)))
    AG, CF = np.empty_like(S), np.empty_like(S)
    for q in range(4):
        B = classes(move_grid(VB, q, (0, 0)))
        FB = np.conj(np.fft.rfft2(B, s=(FN, FN)))
        same = np.fft.irfft2(FA * FB, s=(FN, FN))
        both = np.fft.irfft2(FAs * np.conj(np.fft.rfft2(B.sum(0), s=(FN, FN))), s=(FN, FN))
        agree = np.tensordot(REG_W, same, 1)
        conf = both - same.sum(0)
        AG[q], CF[q] = agree[np.ix_(idx, idx)], conf[np.ix_(idx, idx)]
        S[q] = AG[q] - REG_CONF_W * CF[q]
    j = np.unravel_index(int(np.argmax(S)), S.shape)
    best = float(S[j])
    S2 = S.copy()
    S2[j] = -np.inf
    return dict(q=int(j[0]), k=(int(j[1]) - 2 * GH, int(j[2]) - 2 * GH), agree=float(AG[j]), conflict=float(CF[j]),
                score=best, second=float(S2.max()))


def reg_ok(r) -> bool:
    return (r["agree"] >= REG_MIN_AGREE and r["conflict"] <= REG_MAX_CONF
            and r["score"] - r["second"] >= REG_MARGIN)


class Group:
    """Pieces of map registered to each other: one cell map in a common frame."""

    def __init__(self):
        self.V, self.members = np.zeros((6, GN, GN)), []


class Frag:
    """One piece of map in its own frame."""

    def __init__(self):
        self.pano, self.edge, self.haz, self.food, self.last = {}, {}, set(), {}, {}
        self.g, self.gq, self.gk = Group(), 0, (0, 0)        # its group, and how its cells sit in the group's frame
        self.g.members.append(self)

    def to_group(self, c):
        x, y = rot(c, self.gq)
        return x + self.gk[0], y + self.gk[1]

    def from_group(self, c):
        return rot((c[0] - self.gk[0], c[1] - self.gk[1]), -self.gq)

    def node(self, n):
        self.edge.setdefault(n, [UNKNOWN] * 4)


class MapAgent:
    def __init__(self, L, seed: int = 0, learn: bool = True, register_maps: bool = True):
        self.L, self.rng = L, np.random.default_rng(seed)
        self.frags: list[Frag] = []
        self.t, self.prev_energy, self.last = 0, None, None
        self.register_maps, self.reg_events, self.src = register_maps, [], None
        self.stats = dict(lives=0, merges=0, rejected=0, panos=0, registered=0, reg_checked=0, reg_bad=0)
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
        self._vote(pano)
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
        if self.register_maps:
            self._register()

    # ------------------------------------------------------------------ one map out of the lattice maps
    def _vote(self, pano):
        """Add what this look-around saw to the cell map of the current piece's group."""
        fr = self.cur
        c, k, on_line = cell_votes(pano, self.pos)
        if len(c) == 0 or on_line < 0.9:                     # not lined up with the walls: do not trust it
            return
        x, y = c[:, 0], c[:, 1]
        for _ in range(fr.gq % 4):
            x, y = -y, x
        x, y = x + fr.gk[0], y + fr.gk[1]
        ok = (np.abs(x) <= GH) & (np.abs(y) <= GH)
        np.add.at(fr.g.V, (k[ok], x[ok] + GH, y[ok] + GH), 1.0)

    def _absorb(self, A, B, q, k):
        """Group B joins group A; B's cell c is A's cell rot(c, q) + k."""
        A.V += move_grid(B.V, q, k)
        for f in B.members:
            g = rot(f.gk, q)
            f.g, f.gq, f.gk = A, (f.gq + q) % 4, (g[0] + k[0], g[1] + k[1])
            A.members.append(f)
        B.members = []

    def _register(self):
        A = self.cur.g
        others = []
        for f in self.frags:
            if f.g is not A and f.g not in others:
                others.append(f.g)
        for B in others:
            r = register(A.V, B.V)
            if reg_ok(r):
                self.reg_events.append(dict(r, t=self.t, a=self.cur, a_qk=(self.cur.gq, self.cur.gk),
                                            b=B.members[0], b_qk=(B.members[0].gq, B.members[0].gk)))
                self._absorb(A, B, r["q"], r["k"])
                self.stats["registered"] += 1

    def _leave_group(self, fr):
        if fr in fr.g.members:
            fr.g.members.remove(fr)

    def _to_cur(self, fr, n):
        """Lattice node n of piece fr -> the nearest node of the current piece (same group)."""
        g = fr.to_group((n[0] * STEP, n[1] * STEP))
        c = self.cur.from_group(g)
        return round(c[0] / STEP), round(c[1] / STEP)

    def _free_cell(self, n) -> bool:
        """Does the group's cell map say the cell of node n (current piece) is floor?"""
        x, y = self.cur.to_group((round(n[0] * STEP), round(n[1] * STEP)))
        if abs(x) > GH or abs(y) > GH:
            return False
        v = self.cur.g.V[:, x + GH, y + GH]
        return v[0] > v[1:].sum()

    def _targets(self):
        """Food sites the creature knows: its own, and those of registered pieces at the nearest own node."""
        cur = self.cur
        tg = {n: (v, None) for n, v in cur.food.items()}
        for fr in cur.g.members:
            if fr is cur:
                continue
            for n, v in fr.food.items():
                m = self._to_cur(fr, n)
                if not any(abs(m[0] - o[0]) <= 2 and abs(m[1] - o[1]) <= 2 for o in tg):
                    tg[m] = (v, (fr, n))
        return tg

    def _path_opt(self, goal):
        """Cheapest walk to `goal` when the own piece does not know the way: links not yet tried count as open
        (at double cost) where the group's cell map says floor. A wrong guess is found by touch and replanned."""
        import heapq
        fr = self.cur
        haz = set(fr.haz)
        for f in fr.g.members:
            if f is not fr:
                haz |= {self._to_cur(f, n) for n in f.haz}
        dist, prev, pq = {self.pos: 0}, {self.pos: None}, [(0, self.pos)]
        while pq:
            c, n = heapq.heappop(pq)
            if n == goal:
                path = []
                while prev[n] is not None:
                    n, d = prev[n]
                    path.append(d)
                return path[::-1]
            if c > dist[n]:
                continue
            e = fr.edge.get(n, (UNKNOWN,) * 4)
            for d in range(4):
                m = (n[0] + DIRS[d][0], n[1] + DIRS[d][1])
                if e[d] == BLOCKED or (m in haz and m != goal):
                    continue
                if e[d] == OPEN:
                    w = 1
                elif m == goal or self._free_cell(m):
                    w = 2
                else:
                    continue
                if c + w < dist.get(m, 1e9):
                    dist[m], prev[m] = c + w, (n, d)
                    heapq.heappush(pq, (c + w, m))
        return None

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
        self._leave_group(cur)
        if t[0] % 5 == 0 and t[1] % 5 == 0:                  # a true join moves the frame by whole cells
            kt = rot((2 * t[0] // 5, 2 * t[1] // 5), fr.gq)
            Q, K = (fr.gq + q) % 4, (kt[0] + fr.gk[0], kt[1] + fr.gk[1])     # cur's cells in fr's group
            if cur.g is fr.g:                                # both were registered: does the exact join agree?
                self.stats["reg_checked"] += 1
                self.stats["reg_bad"] += int((Q, K) != (cur.gq, cur.gk))
            else:
                Qg = (Q - cur.gq) % 4
                kc = rot(cur.gk, Qg)
                self._absorb(fr.g, cur.g, Qg, (K[0] - kc[0], K[1] - kc[1]))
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
                self._leave_group(self.cur)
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
                if self.src is not None and self.src[0] == self.pos:
                    self.src[1].food.pop(self.src[2], None)   # ... and the piece that said so forgets it too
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
        tg = self._targets() if (self.register_maps and energy < HUNGRY) else {n: (v, None) for n, v in fr.food.items()}
        if energy < HUNGRY and tg:
            if self.pos in tg and tg[self.pos][0] < self.t - 12:
                v, src = tg[self.pos]
                if src is not None:                           # known from a registered piece: now also known here
                    fr.food[self.pos] = v
                    self.src = (self.pos, src[0], src[1])
                self.queue.append(EAT)
                return
            sites = sorted(tg, key=lambda n: tg[n][0])
            p = self._path(lambda n: n == sites[0])
            if not p and self.register_maps:
                for goal in sites:                            # oldest site that can be reached at all
                    p = self._path_opt(goal) if goal != self.pos else None
                    if p:
                        break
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
            self._leave_group(self.cur)
        self._new_life()

    def report(self) -> dict:
        big = max(self.frags, key=lambda f: len(f.edge))
        return dict(self.stats, pieces=len(self.frags), places=len(big.edge), looked=len(big.pano),
                    food_sites=len(big.food))
