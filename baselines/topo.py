"""Topo: a creature that builds its own topological map of places inside one life. No backprop, no weights.

Learned inside the life (nothing of this is given):
- how many right turns bring the same view back (K), and that a left turn undoes a right turn (tested, then used);
- places: a place is the ring of K views met while turning once round; a new ring = a new place (exact match
  of the ring at some rotation = a known place);
- links: which place and which facing a forward step leads to, from which place and facing (own experience only);
- a regularity of its own links ("the way back from B starts h turns from the facing I arrived with"), counted
  from links it walked both ways and used only as a prediction that is checked against the stored view;
- which kind of ray disappears when eating works (that kind is then ignored when comparing views);
- where eating worked, and how long a source takes to come back.

Built in (stated plainly): comparing two views ray by ray; "look around when you do not know where you are";
breadth-first search over its own links; hunger = low energy; a jump of energy after EAT = fed; a jump of energy
from nothing = "I blacked out, I may be anywhere"; strong pain = a place to keep out of; touch after FORWARD =
blocked; and one visual habit: it only tries FORWARD where it arrived facing or where the middle of the view is
mirror-symmetric (it walks down the middle of what it sees). No step length, turn angle, grid, coordinates or
position counting anywhere: a place is known only by what it looks like.
"""
from __future__ import annotations

from collections import deque

import numpy as np

from world.config import EAT, FORWARD, N_TYPES, STAY, TURN_LEFT, TURN_RIGHT

TOL = 1e-5          # two rays are "the same" below this difference
HUNGRY = 0.7        # below this energy it wants food
SYM = 3             # mirror test: this many rays each side of the middle
RETRY = 25          # steps before trying an empty source again
BLOCKED = -1


class Topo:
    def __init__(self, L, seed: int = 0, hungry: float = HUNGRY, reverse: bool = True, early: int = 0, tour: bool = False, calibrate: int = 0, robust: float = 0.0, spin: bool = False, accept: bool = False, expect: float = 0.0, spots: int = 1, hunt2: bool = False, probe: bool = False, steady_only: bool = False):
        self.L, self.rng = L, np.random.default_rng(seed)
        self.n, self.hungry, self.use_reverse, self.early = L.n_rays, hungry, reverse, early
        self.K = None                                  # learned: turns per full look-around
        self.l_conf, self.l_ok = 0, True               # learned: left undoes right
        self.trans = np.zeros(N_TYPES, bool)           # learned: ray kinds that vanish when eating works
        self.D = self.T = None                         # stored rings [place, K, n]
        self.np_ = 0
        self.exits, self.allowed, self.eat_tried, self.painful = [], [], [], []
        self.pred = []                                 # predicted (not yet walked) links
        self.food = {}                                 # place -> time it is expected to be there again
        self.tour, self.fails = tour, {}               # tour: use waiting time to look for more sources; fails: empty tries in a row
        self.last_ok, self.regrow = {}, None
        self.hunt, self.turn_sign, self.fed_at = 0, 1, None   # tour: walking towards food I can see
        self.accept, self.reclose = accept, False
        self.spots, self.spin_scores, self.hop = spots, [], 0
        self.probe, self.steady_only = probe, steady_only
        self.hunt2, self.eat_range, self.hunt_grace, self.no_hunt, self.right_shift = hunt2, None, 0, 0, None
        self.expect = expect                           # >0: share of rays that must agree for an EXPECTED view (unsteady body only)
        self.spin = spin or robust > 0                 # find the look-around period from a long spin, not from the first return
        self.robust = robust                           # >0: two views are the same when this share of rays agrees (unsteady body)
        self.tol, self.calib, self.still = TOL, calibrate, []   # calibrate: stand still first and learn how much my own eyes jitter
        self.rev = {}                                  # offset h -> [confirmed, refuted]
        self.rev_h = None
        self.t, self.prev_e, self.prev_view = 0, None, None
        self.loc, self.mode, self.queue, self.last = None, "scan", deque(), None
        self.scan, self.pending, self.hurt = [], None, False
        self.testing_l = False
        self.stats = dict(scans=0, lost=0, places=0, blackouts=0, plans=0, pred_ok=0, pred_bad=0, early=0)

    # ------------------------------------------------------------------ views
    def _view(self, obs):
        L = self.L
        return (np.array(obs[L.ray_dist], dtype=np.float32),
                obs[L.ray_type].reshape(-1, N_TYPES).argmax(1).astype(np.int8))

    def _same(self, a, b) -> bool:
        m = ~(self.trans[a[1]] | self.trans[b[1]])
        if m.sum() < self.n // 4:
            return True                                # almost nothing comparable: do not call it a surprise
        ok = ((np.abs(a[0] - b[0]) < self.tol) & (a[1] == b[1]))[m]
        return bool(ok.mean() >= self.robust) if self.robust else bool(ok.all())

    def _alike(self, a, b) -> bool:
        """Is this the view I expected? With a steady body: the same. With an unsteady one (learned), an expectation
        is met when most rays agree, allowing the whole view to be shifted by one ray either way."""
        if not (self.expect and self.accept is True):
            return self._same(a, b)
        best = 0.0
        for sh in (-1, 0, 1):
            ia = slice(max(0, sh), self.n + min(0, sh))
            ib = slice(max(0, -sh), self.n + min(0, -sh))
            m = ~(self.trans[a[1][ia]] | self.trans[b[1][ib]])
            if m.sum() < self.n // 4:
                return True
            ok = (np.abs(a[0][ia] - b[0][ib]) < self.tol) & (a[1][ia] == b[1][ib])
            best = max(best, float(ok[m].mean()))
        return best >= self.expect

    def _ring_view(self, p, i):
        return self.D[p, i], self.T[p, i]

    def _lookup(self, d, ty):
        """Known place whose ring equals this one at some rotation -> (place, index of the first view)."""
        if self.np_ == 0:
            return None
        SD, ST = self.D[:self.np_], self.T[:self.np_]
        sm = self.trans[ST]
        cm = self.trans[ty]
        if self.robust:                                  # best agreeing place and rotation, if good enough
            best = (self.robust, None)
            for s in range(self.K):
                rd, rt = np.roll(d, s, axis=0), np.roll(ty, s, axis=0)
                m = sm | np.roll(cm, s, axis=0)[None]
                ok = ((np.abs(SD - rd[None]) < self.tol) & (ST == rt[None])) & ~m
                n = (~m).sum(axis=(1, 2))
                frac = np.where(n >= self.K * self.n // 2, ok.sum(axis=(1, 2)) / np.maximum(n, 1), 0.0)
                k = int(frac.argmax())
                if frac[k] >= best[0]:
                    best = (float(frac[k]), (k, s))
            return best[1]
        for s in range(self.K):
            rd, rt = np.roll(d, s, axis=0), np.roll(ty, s, axis=0)   # rd[(j+s)%K] = d[j]
            m = sm | np.roll(cm, s, axis=0)[None]
            ok = ((np.abs(SD - rd[None]) < self.tol) & (ST == rt[None])) | m
            hit = ok.all(axis=(1, 2)) & ((~m).sum(axis=(1, 2)) >= self.K * self.n // 2)
            k = np.nonzero(hit)[0]
            if len(k):
                return int(k[0]), s
        return None

    def _candidates(self, views):
        """How many (place, rotation) are still consistent with the first views of a look-around."""
        SD, ST = self.D[:self.np_], self.T[:self.np_]
        alive = np.ones((self.np_, self.K), bool)
        for j, (d, ty) in enumerate(views):
            idx = (np.arange(self.K) + j) % self.K
            m = self.trans[ST[:, idx]] | self.trans[ty][None, None]
            ok = ((np.abs(SD[:, idx] - d[None, None]) < self.tol) & (ST[:, idx] == ty[None, None])) | m
            alive &= ok.all(axis=2)
        return alive

    def _new_place(self, d, ty):
        if self.D is None:
            self.D = np.zeros((64, self.K, self.n), np.float32)
            self.T = np.zeros((64, self.K, self.n), np.int8)
        if self.np_ == len(self.D):
            self.D = np.concatenate([self.D, np.zeros_like(self.D)])
            self.T = np.concatenate([self.T, np.zeros_like(self.T)])
        p = self.np_
        self.D[p], self.T[p] = d, ty
        self.np_ += 1
        c = self.n // 2
        sym = set()
        for i in range(self.K):
            a, b = slice(c - SYM, c), slice(c, c + SYM)
            if (np.abs(d[i, a] - d[i, b][::-1]) < self.tol).all() and (ty[i, a] == ty[i, b][::-1]).all():
                sym.add(i)
        self.exits.append({})
        self.pred.append({})
        self.allowed.append(sym)
        self.eat_tried.append(False)
        self.painful.append(False)
        self.stats["places"] = self.np_
        return p

    # ------------------------------------------------------------------ looking around
    def _start_scan(self, pending=None):
        self.mode, self.scan, self.pending, self.loc, self.hurt = "scan", [], pending, None, False
        self.queue.clear()
        self.stats["scans"] += 1

    def _scan_step(self, view, pain):
        """Returns True when the look-around is over and self.loc is set."""
        self.hurt |= pain > 0.5
        self.scan.append(view)
        m = len(self.scan) - 1                           # right turns made so far
        if self.K is None and self.spin:               # unsteady body: turn well past one round, take the best return
            if m < 40:
                return False
            sc = self.scan

            def agree(k):                                # how well does the view k turns later agree, over the whole spin
                return float(np.mean([((np.abs(sc[j][0] - sc[j + k][0]) < self.tol) & (sc[j][1] == sc[j + k][1])).mean()
                                      for j in range(len(sc) - k)]))
            self.spin_scores.append({k: agree(k) for k in range(3, 31)})
            if len(self.spin_scores) < self.spots:       # one spot can fool me (a corridor looks the same both ways): spin elsewhere too
                self.hop, self.scan = 3, []
                return False
            score = {k: float(np.mean([d[k] for d in self.spin_scores])) for k in range(3, 31)}
            top = max(score.values())
            self.K = min(k for k, v in score.items() if v >= 0.98 * top)
            if self.accept == "learn":                   # does my look-around close? if it mostly does, my body is steady
                closes = np.mean([self._same(sc[j], sc[j + self.K]) for j in range(len(sc) - self.K)])
                self.accept = bool(closes < 0.8)
                self.stats["closes"] = float(closes)
                if self.steady_only and self.accept:     # unsteady body: the walk to food and the early probing hurt there
                    self.hunt2 = self.probe = False
            self._finish(self.scan[:self.K], back_at=m % self.K)
            return True
        if self.K is None:                               # first look-around: find the period
            if m >= 3 and self._same(view, self.scan[1]) and self._same(self.scan[-2], self.scan[0]):
                self.K = m - 1
                self._finish(self.scan[:self.K], back_at=1)
                return True
            return False
        if self.early and 0 < m + 1 == self.early and self.np_:   # optional: stop early when the start is unambiguous
            alive = self._candidates(self.scan)
            if alive.sum() == 1:
                p, s = map(int, np.argwhere(alive)[0])
                self.stats["early"] += 1
                self._arrive(p, s, (s + m) % self.K)
                return True
        if m < self.K:
            return False
        if not self._same(view, self.scan[0]) and not (self.accept and self.reclose):
            # the round did not close: something moved me; again (accept: with an unsteady body, only one retry)
            self.reclose = True
            self._start_scan(None)
            self.scan.append(view)
            return False
        self.reclose = False
        self._finish(self.scan[:self.K], back_at=0)
        return True

    def _finish(self, views, back_at):
        d, ty = np.stack([v[0] for v in views]), np.stack([v[1] for v in views])
        hit = self._lookup(d, ty)
        if hit is None:
            p, s = self._new_place(d, ty), 0
        else:
            p, s = hit
        self._arrive(p, s, (s + back_at) % self.K)

    def _arrive(self, p, s, now):
        """s = ring index of the facing I arrived with; now = ring index I face at this moment."""
        if self.hurt:
            self.painful[p] = True
        self.allowed[p].add(s)                           # I may always go on the way I was going
        if self.fed_at is not None:                      # I was fed here a moment ago, before I knew the place
            self.eat_tried[p] = True
            self.last_ok[p], self.fails[p] = self.fed_at, 0
            self.food[p] = self.fed_at + (self.regrow or RETRY)
            self.fed_at = None
        if self.pending is not None:
            self._link(self.pending, (p, s))
        self.loc, self.mode, self.pending = (p, now), "go", None

    def _link(self, src, dst):
        (p, i), (q, j) = src, dst
        self.exits[p][i] = (q, j)
        self.pred[p].pop(i, None)
        K = self.K
        # count the regularity: is the way back from q at j+h, landing at p facing i+h?
        for h in range(1, K):
            back = self.exits[q].get((j + h) % K)
            if isinstance(back, tuple):
                r = self.rev.setdefault(h, [0, 0])
                r[0 if back == (p, (i + h) % K) else 1] += 1
        if self.use_reverse:
            best = max(self.rev.items(), key=lambda kv: kv[1][0], default=None)
            if best and best[1][0] >= 8 and best[1][0] >= 9 * best[1][1]:
                self.rev_h = best[0]
            if self.rev_h is not None:
                h = self.rev_h
                if (j + h) % K not in self.exits[q]:
                    self.pred[q][(j + h) % K] = (p, (i + h) % K)

    # ------------------------------------------------------------------ planning on its own links
    def _edges(self, st):
        p, i = st
        K = self.K
        yield TURN_RIGHT, (p, (i + 1) % K)
        if self.l_ok and self.l_conf >= 2:
            yield TURN_LEFT, (p, (i - 1) % K)
        e = self.exits[p].get(i)
        if e is None:
            e = self.pred[p].get(i)
        if isinstance(e, tuple) and not self.painful[e[0]]:
            yield FORWARD, e

    def _bfs(self, goal_fn=None):
        """Breadth-first from where I am. With goal_fn: actions to the nearest goal state. Without: all distances."""
        start = self.loc
        seen, dq = {start: None}, deque([start])
        dist = {start: 0}
        while dq:
            st = dq.popleft()
            if goal_fn is not None and goal_fn(st):
                path = []
                while seen[st] is not None:
                    st, a = seen[st]
                    path.append(a)
                return path[::-1]
            for a, nx in self._edges(st):
                if nx not in seen:
                    seen[nx] = (st, a)
                    dist[nx] = dist[st] + 1
                    dq.append(nx)
        if goal_fn is not None:
            return None
        return seen, dist

    def _untried(self, st):
        p, i = st
        return (i in self.allowed[p] and i not in self.exits[p] and i not in self.pred[p]
                and (not self.painful[p] or p == self.loc[0]))

    def _decide(self, e):
        p, i = self.loc
        self.stats["plans"] += 1
        if not self.eat_tried[p]:
            return [EAT]
        if self.l_ok and self.l_conf < 2:                # does a left turn undo a right turn? try it
            self.testing_l = True
            return [TURN_LEFT]
        if e < self.hungry and self.food:
            seen, dist = self._bfs()
            best = None
            for fp, due in self.food.items():
                ds = [(dist[(fp, j)], j) for j in range(self.K) if (fp, j) in dist]
                if ds:
                    dmin, j = min(ds)
                    cost = max(dmin, due - self.t)
                    if best is None or cost < best[0]:
                        best = (cost, dmin, fp, j, due)
            if best is not None:
                cost, dmin, fp, j, due = best
                wait = due - self.t - dmin
                look = self._bfs(self._untried)
                if self.tour and look is not None and wait > 30:
                    # a source that stayed empty twice is no reason to wait beside it: look elsewhere
                    # (version 1 also made trips that fit into the wait; on dev seeds they cost more than they found)
                    go = self.fails.get(fp, 0) >= 2
                else:
                    go = False
                if not go and (wait <= 30 or e < 0.3 or look is None):
                    if fp == p:
                        if self.probe and due > self.t and e < 0.5 and self.t - self.last_ok.get(p, -10**9) > RETRY:
                            return [EAT]                 # I may have the regrow time wrong: getting hungry beside a source, try it
                        return [EAT] if due <= self.t else [STAY]
                    st, path = (fp, j), []
                    while seen[st] is not None:
                        st, a = seen[st]
                        path.append(a)
                    return path[::-1]
        path = self._bfs(self._untried)
        if path is not None:
            return path + [FORWARD]
        if (not self.food or (self.tour and e < self.hungry)) and len(self.allowed[p]) < self.K:
            # nowhere left to go and never fed (tour: or hungry with no reachable food): try every way
            self.allowed[p] = set(range(self.K))
            return [STAY]
        return [STAY]

    # ------------------------------------------------------------------ one step of life
    def act(self, obs) -> int:
        L = self.L
        self.t += 1
        view = self._view(obs)
        e, pain, touch = float(obs[L.energy]), float(obs[L.pain]), float(obs[L.touch])
        pe, a = self.prev_e, self.last
        self.prev_e = e
        blackout = pe is not None and pe < 0.02 and e > pe + 0.05
        if blackout:
            self.stats["blackouts"] += 1
            self._start_scan(None)
        if self.calib:                                   # the same place seen again and again: any change is my own noise
            self.still.append(view[0])
            self.calib -= 1
            if self.calib == 0 and len(self.still) > 1:
                jitter = float(np.abs(np.diff(np.stack(self.still), axis=0)).max())
                self.tol = max(TOL, 1.5 * jitter)
            self.prev_e, self.prev_view, self.last = e, view, None
            return STAY
        if self.hop:                                     # a few steps to another spot between two spins
            self.hop -= 1
            self.prev_view, self.last = view, FORWARD
            return FORWARD
        if self.tour and self.K is not None:
            h = self._hunt(view, e, pe, touch)
            if h is not None:
                self.prev_view, self.last = view, h
                return h
        if self.mode == "scan":
            if not self._scan_step(view, pain):
                self.prev_view = view
                self.last = TURN_RIGHT
                return TURN_RIGHT
        elif a is not None:
            self._outcome(a, view, e, pe, pain, touch)
            if self.mode == "scan":                      # the outcome was a surprise: look around from here
                self._scan_step(view, pain)
                self.prev_view = view
                self.last = TURN_RIGHT
                return TURN_RIGHT
        if not self.queue:
            self.queue.extend(self._decide(e))
        self.prev_view = view
        self.last = self.queue.popleft()
        return self.last

    def _hunt(self, view, e, pe, touch):
        """With no live source known and hungry: walk towards the ray kind that I learned vanishes when eating works.
        Returns an action, or None to let the map decide. Ends with a look-around, so the spot becomes a place."""
        kinds = np.nonzero(self.trans)[0]
        seen = np.nonzero(self.trans[view[1]])[0] if len(kinds) else []
        mid = (self.n - 1) / 2
        if self.hunt2 and self.right_shift is None and self.last == TURN_RIGHT and self.prev_view is not None:
            # learn once which way the world slides across my eye when I turn right
            a, b, best = self.prev_view[0], view[0], (None, 1e9)
            for k in range(1, self.n // 2):
                for sg in (1, -1):
                    err = float(np.abs(a[k:] - b[:-k]).mean()) if sg > 0 else float(np.abs(a[:-k] - b[k:]).mean())
                    if err < best[1]:
                        best = (-sg * k, err)            # a thing at ray i moves to ray i + shift
            self.right_shift = best[0]
        if self.hunt2:
            ate = self.last == EAT and pe is not None and e > pe + 0.05
            if ate and self.prev_view is not None:       # how near was the food signal when eating worked? remember the farthest
                was = self.prev_view[0][self.trans[self.prev_view[1]]]
                if len(was):
                    self.eat_range = max(self.eat_range or 0.0, float(was.min()))
            if self.hunt and not ate and not len(seen) and self.right_shift and self.hunt_grace < 4:
                # a far, thin thing can slip between two rays: carry on a few steps towards where it should be
                self.hunt_grace += 1
                self.hunt += 1
                if self.last == TURN_RIGHT:
                    self.hunt_off += self.right_shift
                elif self.last == TURN_LEFT:
                    self.hunt_off -= self.right_shift
                if abs(self.hunt_off) <= self.n / 8:
                    return FORWARD
                return TURN_RIGHT if self.hunt_off * self.right_shift < 0 else TURN_LEFT
            if self.hunt and len(seen):
                self.hunt_grace = 0
            if self.hunt and not ate and len(seen) and self.last == FORWARD and touch > 0:
                near = self.eat_range is not None and float(view[0][seen].min()) <= 1.2 * self.eat_range
                if not near:                             # something is in the way: give this one up for a while
                    self.hunt, self.fed_at, self.no_hunt = 0, None, self.t + 150
                    self._start_scan(None)
                    return None
        if self.hunt:
            fed = self.last == EAT and pe is not None and e > pe + 0.05
            if fed or not len(seen) or self.hunt > (120 if self.hunt2 else 60):
                self.hunt, self.fed_at = 0, (self.t if fed else None)
                if self.hunt2 and not fed:               # it did not work from here: do not try the same sight again at once
                    self.no_hunt = self.t + 150
                self._start_scan(None)
                return None
            self.hunt += 1
            off = seen[np.argmin(np.abs(seen - mid))] - mid
            if self.last in (TURN_LEFT, TURN_RIGHT) and abs(off) > abs(self.hunt_off) :
                self.turn_sign = -self.turn_sign          # the turn took it further from the middle: other side
            self.hunt_off = off
            if abs(off) <= self.n / 8:                    # in front of me: step, then try to eat
                if self.hunt2 and self.eat_range is not None:   # I know from how near eating works
                    return EAT if float(view[0][seen].min()) <= 1.2 * self.eat_range and self.last != EAT else FORWARD
                return EAT if self.last == FORWARD or touch > 0 else FORWARD
            if self.hunt2 and self.right_shift:           # turn the way that slides it towards the middle
                return TURN_RIGHT if off * self.right_shift < 0 else TURN_LEFT
            return TURN_RIGHT if off * self.turn_sign > 0 else TURN_LEFT
        gap = 3 * (self.regrow or RETRY)                  # a source I have not eaten from for three regrow times is not "mine" now
        live = any(self.fails.get(p, 0) < 2 and self.t - self.last_ok.get(p, -gap) < gap for p in self.food)
        if len(seen) and e < self.hungry and not live and self.t >= self.no_hunt:
            self.hunt, self.hunt_off, self.hunt_grace = 1, seen[np.argmin(np.abs(seen - mid))] - mid, 0
            self.queue.clear()
            return STAY
        return None

    def _outcome(self, a, view, e, pe, pain, touch):
        p, i = self.loc
        K = self.K
        if a == EAT:
            self.eat_tried[p] = True
            if e > pe + 0.05:                            # fed
                gone = np.bincount(self.prev_view[1], minlength=N_TYPES) - np.bincount(view[1], minlength=N_TYPES)
                self.trans |= gone > 0
                if p in self.last_ok:
                    gap = self.t - self.last_ok[p]
                    self.regrow = gap if self.regrow is None else min(self.regrow, gap)
                self.last_ok[p] = self.t
                self.food[p] = self.t + (self.regrow or RETRY)
                self.fails[p] = 0
            elif p in self.food:
                if self.regrow is not None and self.t >= self.last_ok.get(p, self.t) + self.regrow:
                    self.fails[p] = self.fails.get(p, 0) + 1     # empty although it should have regrown by now
                back_off = 2 ** min(max(self.fails.get(p, 0) - 1, 0), 6) if self.tour else 1
                self.food[p] = self.t + RETRY * back_off
        elif a in (TURN_RIGHT, TURN_LEFT):
            j = (i + (1 if a == TURN_RIGHT else -1)) % K
            if self._alike(view, self._ring_view(p, j)):
                self.loc = (p, j)
                if a == TURN_LEFT and self.testing_l:
                    self.l_conf += 1
            else:
                if a == TURN_LEFT and self.testing_l:
                    self.l_ok = False
                self.stats["lost"] += 1
                self._start_scan(None)
            self.testing_l = False
        elif a == FORWARD:
            known = self.exits[p].get(i)
            if touch > 0:
                self.exits[p][i] = BLOCKED
                self.pred[p].pop(i, None)
                self.queue.clear()
                return
            guess = known if isinstance(known, tuple) else self.pred[p].get(i)
            if isinstance(guess, tuple) and self._alike(view, self._ring_view(*guess)):
                if not isinstance(known, tuple):         # a predicted link held: now it is a walked one
                    self.stats["pred_ok"] += 1
                    self._link((p, i), guess)
                self.loc = guess
                if pain > 0.5:
                    self.painful[guess[0]] = True
                    self.queue.clear()
                return
            if isinstance(guess, tuple):
                self.stats["lost" if isinstance(known, tuple) else "pred_bad"] += 1
            self._start_scan((p, i))

    def report(self) -> dict:
        return dict(self.stats, K=self.K, left_undoes_right=bool(self.l_ok and self.l_conf >= 2),
                    vanishing_kinds=np.nonzero(self.trans)[0].tolist(), food_places=len(self.food),
                    regrow=self.regrow, way_back=self.rev_h,
                    links=sum(isinstance(v, tuple) for ex in self.exits for v in ex.values()))
