"""`TabularModel`: a model-based tabular learner with no backprop and no hand-written map of the maze.

What it does, all inside one life:
- recodes each look into a discrete state it defines itself (coarse code of the ray distances per sector, of the
  landmark colours, and of food if food is in view), optionally joined with its own last few actions;
- counts what it lived: N(state, action), the summed internal reward, and N(state, action -> next state);
- plans by value iteration over these counts (a few sweeps per step);
- explores with count-based optimism: an untried (state, action) is worth `v_new` (novelty belongs to untried
  actions only; the decaying bonus beta / sqrt(N) is kept as an option, default off: it fed on self-loops);
- short-lived fatigue: a (state, action) just used is worth a little less for ~`tau` steps, which breaks the
  turn-left / turn-right loops that aliased states cause.
Internal reward = rise of its own energy - pain_w * pain. It never reads the world's `info`.
Measured behaviour (benchmarks/learn_a.py, seeds 900-909): when it works it mostly waits beside ONE food source
and eats it each time it regrows (a "camper", about 16-17 food per 5 000 steps); it does not tour the three sources.

What it does NOT have: step length, turn angle, grid, coordinates, path integration, the meaning of any action.
What is hand-written (stated limit): the coarse code itself (sector pooling, geometric distance bins, "food in view
is coded by its bearing and distance") and the constants below.
"""
from __future__ import annotations

import numpy as np

from world.config import N_ACTIONS, N_TYPES, T_FOOD


class TabularModel:
    def __init__(self, L, seed: int = 0, sectors: int = 4, levels: int = 5, hist: int = 0, gamma: float = 0.98,
                 beta: float = 0.0, v_new: float = 0.1, sweeps: int = 3, pain_w: float = 0.3,
                 food_place: bool = False, eps: float = 0.0, fatigue: float = 0.02, tau: float = 30.0, prior: bool = False, rel: bool = True, colours: bool = True, cap: int = 1 << 15):
        self.L, self.rng = L, np.random.default_rng([seed, 9001])
        self.sectors, self.levels, self.hist = sectors, levels, hist
        self.gamma, self.beta, self.v_new, self.sweeps, self.pain_w = gamma, beta, v_new, sweeps, pain_w
        self.food_place, self.colours, self.eps = food_place, colours, eps
        self.fatigue, self.decay, self.prior = fatigue, float(np.exp(-1.0 / tau)), prior
        self.rel = rel
        n = L.n_rays
        self.sec = np.minimum(np.arange(n) * sectors // n, sectors - 1)
        self.edges = 0.04 * 1.7 ** np.arange(levels - 1)          # geometric bins of distance / max range
        self.fedges = np.array([0.02, 0.04, 0.07, 0.12, 0.2, 0.35])
        self.ids: dict = {}
        self.cap = cap
        self.N = np.zeros((cap, N_ACTIONS))
        self.R = np.zeros((cap, N_ACTIONS))
        self.Q = np.full((cap, N_ACTIONS), v_new)
        self.V = np.full(cap, v_new)
        self.tr = np.zeros((cap, N_ACTIONS))                     # short-lived fatigue of (state, action)
        self.tt = np.zeros((cap, N_ACTIONS))
        self.moved = np.ones(N_ACTIONS)                           # per action: tries, and tries that changed the state
        self.tries = np.ones(N_ACTIONS)
        self.edge: dict = {}
        self.e_sa = np.zeros(cap * 8, np.int64)
        self.e_s2 = np.zeros(cap * 8, np.int64)
        self.e_n = np.zeros(cap * 8)
        self.n_e = 0
        self.prev = None                                          # (state, action, energy)
        self.recent: tuple = ()
        self.t = 0

    # ------------------------------------------------------------------ senses -> state
    def code(self, obs) -> tuple:
        L = self.L
        d = np.asarray(obs[L.ray_dist], float)
        ty = np.asarray(obs[L.ray_type]).reshape(-1, N_TYPES).argmax(1)
        food = ty == T_FOOD
        if food.any():
            k = np.flatnonzero(food)
            j = k[np.argmin(d[k])]
            fcode = (1 + int(j * 5 // len(d)), int(np.searchsorted(self.fedges, d[j])))
            if not self.food_place:
                mid = slice(len(d) // 2 - 2, len(d) // 2 + 2)
                rest = d[mid][~food[mid]]
                return ("f",) + fcode + (bool(rest.size and rest.min() < 0.04),)
        else:
            fcode = (0, 0)
        out = []
        for s in range(self.sectors):
            m = (self.sec == s) & ~food
            if not m.any():
                out.append(-1)
                continue
            q = int(np.searchsorted(self.edges, d[m].mean()))
            if self.colours:
                c = np.bincount(ty[m], minlength=N_TYPES)
                c[:2] = 0
                q += self.levels * (int(c.argmax()) if c.any() else 0)
            out.append(q)
        return ("p",) + tuple(out) + (fcode if self.food_place else ())

    def _id(self, key) -> int:
        i = self.ids.get(key)
        if i is None:
            i = len(self.ids)
            if i >= self.cap:
                return self.cap - 1                               # table full: everything new is one state
            self.ids[key] = i
        return i

    # ------------------------------------------------------------------ learning and planning
    def _learn(self, s, a, r, s2):
        self.N[s, a] += 1
        self.tries[a] += 1
        self.moved[a] += (s2 != s) or r > 0
        self.R[s, a] += r
        k = (s * N_ACTIONS + a, s2)
        e = self.edge.get(k)
        if e is None:
            if self.n_e >= len(self.e_n):
                return
            e = self.edge[k] = self.n_e
            self.e_sa[e], self.e_s2[e] = k
            self.n_e += 1
        self.e_n[e] += 1

    def _plan(self):
        n, E = len(self.ids), self.n_e
        if n == 0:
            return
        N = self.N[:n].ravel()
        tried = N > 0
        Nc = np.maximum(N, 1)
        base = self.R[:n].ravel() / Nc + self.beta / np.sqrt(Nc)
        sa, s2, w = self.e_sa[:E], self.e_s2[:E], self.e_n[:E]
        V = self.V
        new = np.tile(self.v_new * (self.moved / self.tries if self.prior else np.ones(N_ACTIONS)), n)
        for _ in range(self.sweeps):
            ev = np.bincount(sa, weights=w * V[s2], minlength=n * N_ACTIONS)
            Q = np.where(tried, base + self.gamma * ev / Nc, new).reshape(n, N_ACTIONS)
            V[:n] = Q.max(1)
        self.Q[:n] = Q

    def act(self, obs) -> int:
        L = self.L
        self.t += 1
        e, pain = float(obs[L.energy]), float(obs[L.pain])
        key = self.code(obs)
        if self.hist:
            key = key + self.recent[-self.hist:]
        s = self._id(key)
        if self.prev is not None:
            ps, pa, pe = self.prev
            self._learn(ps, pa, max(e - pe, 0.0) - self.pain_w * pain, s)
        self._plan()
        q = self.Q[s]
        if self.fatigue:
            f = self.tr[s] * self.decay ** (self.t - self.tt[s])
            q = q - self.fatigue * f * (np.abs(q).max() if self.rel else 1.0)
        best = np.flatnonzero(q >= q.max() - 1e-9)
        a = int(best[self.rng.integers(len(best))])
        if self.eps and self.rng.random() < self.eps:
            a = int(self.rng.integers(N_ACTIONS))
        if self.fatigue:
            self.tr[s, a], self.tt[s, a] = f[a] + 1.0, self.t
        self.prev = (s, a, e)
        self.recent = (self.recent + (a,))[-4:]
        return a
