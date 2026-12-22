"""Cell-level map creature (approach B to Tolman-0; see research/PROTOCOL_PREDICT_FIRST.md and abi/mapper.py).

Every life starts exactly at a cell centre, so all lives share the same grid of 1 x 1 cells even when their
0.4-step lattices differ. The map's places are therefore CELLS:
- path integration (sense-only, as in mapper.py) gives the lattice node (i, j) of this life; the cell is
  (floor(0.5 + 0.4 i), floor(0.5 + 0.4 j)) from the start cell, in this life's wall-aligned frame;
- links between adjacent cells are learned from successful moves across a border (open), from bumps (blocked),
  and from looking straight down a corridor (the two middle rays give the distance to the wall ahead, hence how
  many cells in a row are open);
- a look-around is stored per cell, taken only at the cell's exact centre;
- a new life is a separate piece until it is joined to the global map. A join needs a quarter-turn + shift with
  ZERO disagreeing links and enough evidence: two exact look-around matches, or one match plus K_PANO agreeing
  links, or (no match: the lattices of two lives can differ, then no look-around can ever match) K_TOPO agreeing
  links with no rival placement. Pieces of lives that ended unjoined are kept and tried again later;
- food is remembered per cell.
Senses used: the observation only (vision, touch, energy, pain). Never the world's `info`.
Rate/symbol level, a designed program, not spiking neurons: stated limit.
"""
from __future__ import annotations

import math
import warnings
from collections import deque

import numpy as np

from abi.mapper import BLOCKED, DIRS, FOV, HUNGRY, MAX_RANGE, OPEN, TAU, UNKNOWN, MapAgent, rot
from world.config import EAT, FORWARD, N_TYPES, STAY, T_FOOD, TURN_LEFT, TURN_RIGHT

K_PANO2 = 12      # agreeing links needed next to TWO exact look-around matches
K_PANO = 24       # agreeing links needed next to ONE exact look-around match
K_TOPO = 48       # agreeing links needed with no look-around match
RIVAL = 0.5       # ...and no other contradiction-free placement with more than RIVAL * that many agreeing links
MAX_ORPHANS = 10  # pieces of unjoined past lives kept for later joining
DELTA = FOV / 62  # angle of the two middle rays (15, 16 of 32) off the heading
OFF, SIZE = 64, 128
LEGAL = (3, 5, 7)  # tenths of a cell: where the body lies wholly inside the cell's row/column


class Piece:
    """A piece of cell map in its own frame."""
    n_made = 0

    def __init__(self):
        self.edge, self.pano, self.haz, self.food, self.last, self.bad = {}, {}, set(), {}, {}, {}
        self.votes = {}                                # (q, t) -> number of exact look-around matches
        Piece.n_made += 1
        self.id = -1

    def node(self, c):
        self.edge.setdefault(c, [UNKNOWN] * 4)

    def put(self, c, d, v) -> bool:
        """Set one side of a link. True if it contradicts what was known."""
        self.node(c)
        old = self.edge[c][d]
        self.edge[c][d] = v
        return old != UNKNOWN and old != v

    def link(self, c, d, v) -> bool:
        bad = self.put(c, d, v)
        if v == OPEN:
            bad |= self.put((c[0] + DIRS[d][0], c[1] + DIRS[d][1]), (d + 2) % 4, OPEN)
        return bad


class CellMapAgent:
    _feat = MapAgent._feat
    _wall_points = MapAgent._wall_points
    _align = MapAgent._align

    def __init__(self, L, seed: int = 0):
        self.L, self.rng = L, np.random.default_rng(seed)
        self.G: Piece | None = None
        self.orphans: list[Piece] = []
        self.t, self.prev_energy, self.last = 0, None, None
        self.stats = dict(lives=0, joins_pano=0, joins_topo=0, joins_orphan=0, unjoined=0, contra=0, panos=0)
        self.join_log: list[dict] = []
        self._gs = None
        self._new_life()

    # ------------------------------------------------------------------ where am I
    def lcell(self):
        return ((5 + 4 * self.i) // 10, (5 + 4 * self.j) // 10)

    def to_map(self, lc):
        r = rot(lc, self.q)
        return (r[0] + self.tr[0], r[1] + self.tr[1])

    def mcell(self):
        return self.to_map(self.lcell())

    def _centred(self) -> bool:
        return self.i % 5 == 0 and self.j % 5 == 0

    # ------------------------------------------------------------------ lives
    def _new_life(self):
        self.stats["lives"] += 1
        self.life_id = self.stats["lives"]
        self.i = self.j = self.hi = 0
        self.q, self.tr = 0, (0, 0)
        self.M = Piece()
        self.M.id = self.life_id
        self.M.node((0, 0))
        if self.G is None:
            self.G, self.joined = self.M, True
        else:
            self.joined = False
            self._try_orphans()
        self.queue = deque()
        self.mode, self.buf, self.aligned = "pano", {}, False

    def _end_life(self):
        if not self.joined:
            self.stats["unjoined"] += 1
            if len(self.M.edge) > 1:
                self.orphans.append(self.M)
                del self.orphans[:-MAX_ORPHANS]

    def _try_orphans(self):
        again = True
        while again:
            again = False
            for P in list(self.orphans):
                P.votes = {}
                for c, arr in P.pano.items():
                    self._vote(P, c, arr)
                r = self._register(P, [(0, 0)])
                if r is not None:
                    self._merge(P, r, "orphan")
                    self.orphans.remove(P)
                    again = True

    # ------------------------------------------------------------------ joining pieces
    def _pano_matches(self, arr):
        """Exact matches of a look-around (12, F) in a piece's frame against the global map's stored ones."""
        G = self.G
        if not G.pano:
            return []
        if self._gs is None or self._gs[0] != len(G.pano):
            keys = list(G.pano)
            self._gs = (len(keys), keys, np.stack([G.pano[k] for k in keys]))
        _, keys, S = self._gs
        out = []
        with np.errstate(all="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for qq in range(4):
                A = np.roll(arr, 3 * qq, axis=0)
                d0 = np.nanmean((S[:, 0] - A[0][None]) ** 2, axis=1)
                for k in np.nonzero(~(d0 >= TAU))[0]:          # NaN (nothing comparable in that view) passes on
                    d = np.nanmean((S[k] - A) ** 2)
                    if d < TAU:
                        out.append((qq, keys[k]))
        return out

    def _vote(self, P, c, arr):
        for qq, g in self._pano_matches(arr):
            r = rot(c, qq)
            key = (qq, (g[0] - r[0], g[1] - r[1]))
            P.votes[key] = P.votes.get(key, 0) + 1

    def _register(self, P, anchors):
        """Find the quarter-turn + shift that lays piece P on the global map, or None."""
        G = self.G
        cands = set(P.votes)
        for a in anchors:
            for qq in range(4):
                r = rot(a, qq)
                cands.update((qq, (g[0] - r[0], g[1] - r[1])) for g in G.edge)
        if not cands:
            return None
        garr = np.zeros((SIZE, SIZE, 4), np.int8)
        gk = np.array(list(G.edge))
        garr[gk[:, 0] + OFF, gk[:, 1] + OFF] = np.array(list(G.edge.values()), np.int8)
        cells = np.array(list(P.edge))
        vals = np.array(list(P.edge.values()), np.int8)
        res = []
        for qq in range(4):
            T = np.array([t for (q_, t) in cands if q_ == qq])
            if len(T) == 0:
                continue
            rc = np.array([rot(tuple(c), qq) for c in cells])
            v = np.roll(vals, qq, axis=1)[:, None, :]
            g = garr[rc[:, 0, None] + T[None, :, 0] + OFF, rc[:, 1, None] + T[None, :, 1] + OFF]
            both = (g > 0) & (v > 0)
            agree, contra = (both & (g == v)).sum((0, 2)), (both & (g != v)).sum((0, 2))
            for k in np.nonzero(contra == 0)[0]:
                t = (int(T[k, 0]), int(T[k, 1]))
                res.append((int(agree[k]), P.votes.get((qq, t), 0), qq, t))
        if not res:
            return None
        res.sort(reverse=True)
        A, pv, qq, t = max(res, key=lambda r: (r[1], r[0]))     # look-around evidence first
        others = [r for r in res if (r[2], r[3]) != (qq, t)]
        rival = max((r[0] for r in others), default=0)          # twins exist: the placement must stand alone
        if rival > RIVAL * A or (pv and any(r[1] >= pv for r in others)):
            return None
        if (pv >= 2 and A >= K_PANO2) or (pv == 1 and A >= K_PANO):
            return dict(q=qq, t=t, A=A, pv=pv, kind="pano")
        if pv == 0 and A >= K_TOPO:
            return dict(q=qq, t=t, A=A, pv=pv, kind="topo")
        return None

    def _merge(self, P, r, how):
        G, qq, t = self.G, r["q"], r["t"]
        f = lambda c: (rot(c, qq)[0] + t[0], rot(c, qq)[1] + t[1])
        for c, e in P.edge.items():
            m = f(c)
            G.node(m)
            for d in range(4):
                if e[d] != UNKNOWN:
                    G.edge[m][(d + qq) % 4] = e[d]
        for c, arr in P.pano.items():
            G.pano.setdefault(f(c), np.roll(arr, 3 * qq, axis=0))
        G.haz |= {f(c) for c in P.haz}
        for c, v in P.last.items():
            G.last[f(c)] = max(v, G.last.get(f(c), 0))
        for c, v in P.food.items():
            G.food[f(c)] = max(v, G.food.get(f(c), -1))
        for c, v in P.bad.items():
            G.bad[f(c)] = max(v, G.bad.get(f(c), 0))
        self._gs = None
        self.stats["joins_orphan" if how == "orphan" else "joins_" + r["kind"]] += 1
        self.join_log.append(dict(r, life=P.id, how=how, step=self.t))

    # ------------------------------------------------------------------ senses -> map
    def _set(self, lc, ld, v):
        """Link knowledge in this life's frame -> the current map."""
        if self.M.link(self.to_map(lc), (ld + self.q) % 4, v):
            self.stats["contra"] += 1

    def _links(self, feat, h):
        """Looking straight along an axis: the two middle rays give the wall ahead -> the row of open cells."""
        f = feat.reshape(-1, 7)[15:17]
        if np.isnan(f).any() or (f[:, 1:6].sum(1) == 0).any():
            return
        D = f[:, 0].astype(float) * MAX_RANGE * math.cos(DELTA)
        if abs(D[0] - D[1]) > 1e-3:
            return
        D, d = float(D.mean()), h // 3
        x10, y10 = 5 + 4 * self.i, 5 + 4 * self.j
        along, lat = (x10, y10) if d % 2 == 0 else (y10, x10)
        lat = (lat % 10) / 10
        if min(lat, 1 - lat) - math.tan(DELTA) * D < 0.05:
            return
        s = 1 if d < 2 else -1
        face = along / 10 + s * D
        m = round(face)
        if abs(face - m) > 0.02:
            return
        n = (m - 1 - along // 10) if s > 0 else (along // 10 - m)
        if n < 0:
            return
        c = self.lcell()
        for _ in range(n):
            self._set(c, d, OPEN)
            c = (c[0] + DIRS[d][0], c[1] + DIRS[d][1])
        self._set(c, d, BLOCKED)

    def _see_food(self, obs):
        L = self.L
        ty = obs[L.ray_type].reshape(-1, N_TYPES)[:, T_FOOD] > 0
        if not ty.any():
            return
        k = np.nonzero(ty)[0]
        for grp in np.split(k, np.nonzero(np.diff(k) > 1)[0] + 1):
            j = grp[len(grp) // 2]
            a = self.hi * math.pi / 6 - FOV / 2 + FOV * j / (len(ty) - 1)
            d = float(obs[L.ray_dist][j]) * MAX_RANGE + 0.25
            x, y = 0.5 + 0.4 * self.i + d * math.cos(a), 0.5 + 0.4 * self.j + d * math.sin(a)
            lc = (math.floor(x), math.floor(y))
            if math.hypot(x - lc[0] - 0.5, y - lc[1] - 0.5) > 0.3:
                continue                                       # half hidden: position not trusted
            c = self.to_map(lc)
            if c not in self.M.food and self.M.bad.get(c, -10**9) < self.t - 300:
                self.M.food[c] = -1                            # seen, never eaten

    def _integrate(self, obs):
        L, a = self.L, self.last
        e, pain = float(obs[L.energy]), float(obs[L.pain])
        if self.prev_energy is not None and self.prev_energy < 0.25 and abs(e - 0.3) < 1e-6 and pain >= 1.0:
            self._end_life()
            self._new_life()
        elif a == FORWARD:
            d = self.hi // 3
            dx, dy = DIRS[d]
            x10, y10 = 5 + 4 * self.i, 5 + 4 * self.j
            u, lat = (x10 % 10, y10 % 10) if dx else (y10 % 10, x10 % 10)
            if obs[L.touch] > 0:
                crossing = u in ((5, 7) if dx + dy > 0 else (5, 3))
                if crossing and lat in LEGAL:                  # the body met the next cell: it is a wall
                    self._set(self.lcell(), d, BLOCKED)
                self.queue.clear()
            else:
                c0 = self.lcell()
                self.i, self.j = self.i + dx, self.j + dy
                if self.lcell() != c0:
                    self._set(c0, d, OPEN)
                if pain >= 1.0:
                    self.M.haz.add(self.mcell())
                    self.queue.clear()
        elif a == TURN_RIGHT:
            self.hi = (self.hi + 1) % 12
        elif a == TURN_LEFT:
            self.hi = (self.hi - 1) % 12
        elif a == EAT:
            c, M = self.mcell(), self.M
            if e - self.prev_energy > 0.1:
                M.food[c] = self.t
            elif M.food.get(c, 0) == -1:
                del M.food[c]                                  # looked like food from afar; nothing here
                M.bad[c] = self.t
            else:
                M.food[c] = self.t                             # eaten before: it is regrowing
        self.prev_energy = e

    def _after_pano(self):
        if not self.aligned:                                   # life start: line up with the walls first
            a = self._align(self.buf)
            self.buf = {(h - a) % 12: v for h, v in self.buf.items()}
            self.hi = (self.hi - a) % 12
            self.aligned = True
        for h in (0, 3, 6, 9):
            self._links(self.buf[h], h)
        arr = np.stack([self.buf[h] for h in range(12)])
        self.stats["panos"] += 1
        if self.joined:
            self.G.pano.setdefault(self.mcell(), np.roll(arr, 3 * self.q, axis=0))
            self._gs = None
        else:
            self.M.pano[self.lcell()] = arr
            self._vote(self.M, self.lcell(), arr)

    # ------------------------------------------------------------------ acting
    def _path(self, goal_fn):
        """Breadth-first over known open links between cells; hazard cells are not entered."""
        M, start = self.M, self.mcell()
        seen, dq = {start: None}, deque([start])
        while dq:
            n = dq.popleft()
            if n != start and goal_fn(n):
                path = []
                while seen[n] is not None:
                    n, d = seen[n]
                    path.append(d)
                return path[::-1]
            for d in range(4):
                m = (n[0] + DIRS[d][0], n[1] + DIRS[d][1])
                if M.edge[n][d] == OPEN and m in M.edge and m not in seen and m not in M.haz:
                    seen[m] = (n, d)
                    dq.append(m)
        return None

    def _face(self, ld, h=None):
        k = (3 * ld - (self.hi if h is None else h)) % 12
        return [TURN_RIGHT] * k if k <= 6 else [TURN_LEFT] * (12 - k)

    def _walk(self, path):
        """Cell path (map directions) -> turns and 0.4-steps; each leg ends wholly inside the next cell."""
        x, y, h, out = 5 + 4 * self.i, 5 + 4 * self.j, self.hi, []
        for md in path:
            d = (md - self.q) % 4
            out += self._face(d, h)
            h = 3 * d
            dx, dy = DIRS[d]
            c0 = (x // 10, y // 10)
            while True:
                x, y = x + 4 * dx, y + 4 * dy
                out.append(FORWARD)
                if (x // 10, y // 10) != c0 and (x if dx else y) % 10 in LEGAL:
                    break
        return out

    def _pano_cell(self, c) -> bool:
        """Is map cell c one whose centre lies on this life's lattice?"""
        lc = rot((c[0] - self.tr[0], c[1] - self.tr[1]), -self.q)
        return lc[0] % 2 == 0 and lc[1] % 2 == 0

    def _decide(self, energy):
        d = self.hi // 3
        if self.hi % 3 == 0 and ((5 + 4 * self.i) if d % 2 == 0 else (5 + 4 * self.j)) % 10 not in LEGAL:
            self.queue.append(FORWARD)                         # stopped astride a border: finish the step
            return
        if not self.joined:
            r = self._register(self.M, [self.lcell(), (0, 0)])
            if r is not None:
                P = self.M
                self._merge(P, r, "live")
                self.M, self.q, self.tr, self.joined = self.G, r["q"], r["t"], True
        M, c = self.M, self.mcell()
        hungry = energy < HUNGRY
        fed = hungry and bool(M.food)
        if self._centred() and c not in M.pano and not fed:
            self.mode, self.buf = "pano", {}
            return
        if fed:
            if c in M.food and M.food[c] < self.t - 12:
                self.queue.append(EAT)
                return
            for site in sorted(M.food, key=lambda n: M.food[n]):
                p = self._path(lambda n: n == site)
                if p:
                    self.queue.extend(self._walk(p))
                    return
        unknown = [k for k in range(4) if M.edge[c][k] == UNKNOWN]
        if unknown:
            k = unknown[int(self.rng.integers(len(unknown)))]
            turns = self._face((k - self.q) % 4)
            self.queue.extend(turns if turns else self._walk([k]))   # looking that way usually settles it
            return
        p = self._path(lambda n: UNKNOWN in M.edge[n] or (not fed and n not in M.pano and self._pano_cell(n)))
        if p:
            self.queue.extend(self._walk(p))
        elif hungry:                                           # map known, hungry, no food in reach: search,
            cells = [n for n in M.edge if n not in M.haz and n != c]
            old = min(cells, key=lambda n: M.last.get(n, 0)) if cells else None   # oldest visit first
            p = self._path(lambda n: n == old) if old is not None else None
            self.queue.extend(self._walk(p) if p else [STAY])
        else:
            self.queue.append(STAY)

    def act(self, obs) -> int:
        self.t += 1
        self._integrate(obs)
        if self.aligned:
            self.M.last[self.mcell()] = self.t
            if self.hi % 3 == 0:
                self._links(self._feat(obs), self.hi)
            self._see_food(obs)
        if self.mode != "pano" and not self.queue:
            self._decide(float(obs[self.L.energy]))
        if self.mode == "pano":                                # look around: one view per heading
            self.buf[self.hi] = self._feat(obs)
            if len(self.buf) == 12:
                self.mode = "move"
                with np.errstate(all="ignore"), warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    self._after_pano()
            self.last = TURN_RIGHT                             # the 12th turn brings the starting heading back
            return self.last
        self.last = self.queue.popleft() if self.queue else STAY
        return self.last

    def picked_up(self):
        """The experimenter moved the animal: it knows (as a carried rat does) and starts a new piece of map."""
        self._end_life()
        self._new_life()

    def report(self) -> dict:
        G = self.G
        unknown = sum(e.count(UNKNOWN) for e in G.edge.values())
        return dict(self.stats, pieces=1 + len(self.orphans) + (0 if self.joined else 1), places=len(G.edge),
                    looked=len(G.pano), food_sites=len(G.food), unknown_links=unknown)
