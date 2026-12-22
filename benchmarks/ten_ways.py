"""Ten ways to a creature without an LLM, one common test (research/PROTOCOL_TEN_WAYS.md, 62d6349).

One life of LIFE steps in the C0 maze, food present. Score = food eaten in the last WINDOW steps.

    python -m benchmarks.ten_ways smoke              # seed 900, 3 000-step lives: crash check only
    python -m benchmarks.ten_ways run                # seeds 740-744, each once
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import time

import numpy as np

from common.runlog import new_run, write_json
from common.seeding import stream

LIFE, WINDOW, WORKERS = 25_000, 5_000, 2
SEEDS = list(range(740, 745))
ARMS = ("random", "reflex", "evolved", "lin", "curious", "dqn", "episodic", "spiking", "spiking_td", "map", "cellmap")


class Hash:
    """Random-projection hash of the recoded view (vision + smell only): a crude 'what place is this'."""

    def __init__(self, L, bits, seed):
        self.sl = slice(0, L.smell + 1)
        self.P = stream(seed, f"ten.hash.{bits}").standard_normal((bits, L.smell + 1))
        self.w = 1 << np.arange(bits)

    def __call__(self, x):
        return int(((self.P @ (x[self.sl] - 0.5)) > 0) @ self.w)


def rl_arm(learner, L, obs, bonus=None):
    """Wrap a _Learner (act(x), learn(x, a, r, x2, done)) as act(obs). The faint flag is never given."""
    from baselines.standard_learners import encode
    from benchmarks.learnability import Reward
    rew, st = Reward("abi", obs, L), {}

    def act(o):
        x2 = encode(o, L)
        if "a" in st:
            r = rew(o, None)
            if bonus is not None:
                r += bonus(x2)
            learner.learn(st["x"], st["a"], r, x2, False)
        st["x"], st["a"] = x2, learner.act(x2)
        return st["a"]

    return act


class Episodic:
    """Episodic control: for (view hash, action) keep the best discounted return over the next H steps."""
    H, GAMMA = 50, 0.97

    def __init__(self, L, seed):
        from baselines.standard_learners import N_ACTIONS, epsilon
        self.hash, self.eps, self.na = Hash(L, 14, seed), epsilon, N_ACTIONS
        self.Q = np.full((1 << 14, N_ACTIONS), np.nan)
        self.rng, self.t, self.buf = stream(seed, "ten.episodic"), 0, []
        self.g = self.GAMMA ** np.arange(self.H)

    def act(self, x):
        k = self.hash(x)
        self.t += 1
        q = self.Q[k]
        if self.rng.random() < self.eps(self.t) or np.isnan(q).all():
            a = int(self.rng.integers(self.na))
        else:
            a = int(np.nanargmax(q))
        self.key = k
        return a

    def learn(self, x, a, r, x2, done):
        self.buf.append((self.key, a, r))
        if len(self.buf) > self.H:
            k, a0, _ = self.buf[0]
            ret = float(self.g @ np.array([b[2] for b in self.buf[:self.H]]))
            self.Q[k, a0] = ret if np.isnan(self.Q[k, a0]) else max(self.Q[k, a0], ret)
            self.buf.pop(0)


def evolve_reflex(seed, L):
    """OpenAI-ES on a fixed linear policy, lives in a copy of the same maze. Returns act(obs)."""
    from baselines.standard_learners import N_ACTIONS, encode
    from benchmarks.learnability import make_world
    POP, GENS, STEPS, SIGMA, LR = 16, 40, 1_500, 0.1, 0.05
    rng = stream(seed, "ten.evolved")
    n = L.size
    mean = np.zeros(N_ACTIONS * n)

    def fitness(theta):
        w = make_world("maze", seed, "train")
        W = theta.reshape(N_ACTIONS, n)
        o = w.observe()
        for _ in range(STEPS):
            o, _i = w.step(int(np.argmax(W @ encode(o, L) + 0.5 * rng.standard_normal(N_ACTIONS))))
        return w.stats["food_eaten"] - 0.2 * w.stats["faints"]

    for _ in range(GENS):
        eps = rng.standard_normal((POP // 2, len(mean)))
        eps = np.concatenate([eps, -eps])
        f = np.array([fitness(mean + SIGMA * e) for e in eps])
        ranks = np.argsort(np.argsort(f)) / (POP - 1) - 0.5
        mean = mean + LR / (POP * SIGMA) * (ranks @ eps)
    W = mean.reshape(N_ACTIONS, n)
    return lambda o: int(np.argmax(W @ encode(o, L) + 0.5 * rng.standard_normal(N_ACTIONS)))


def make_arm(arm, seed, w, obs):
    L = w.obs_layout
    if arm == "random":
        from baselines.random_agent import RandomAgent
        return RandomAgent(seed).act
    if arm == "reflex":
        from baselines.smell_reflex import SmellReflexAgent
        return SmellReflexAgent(L, seed).act
    if arm == "evolved":
        return evolve_reflex(seed, L)
    if arm in ("lin", "curious"):
        from baselines.standard_learners import LinearSarsa
        bonus = None
        if arm == "curious":
            h, cnt = Hash(L, 12, seed), np.zeros(1 << 12)

            def bonus(x):
                k = h(x)
                cnt[k] += 1
                return 0.1 / np.sqrt(cnt[k])
        return rl_arm(LinearSarsa(L.size, seed, alpha=0.03), L, obs, bonus)
    if arm == "dqn":
        from baselines.standard_learners import DQN
        return rl_arm(DQN(L.size, seed, lr=1e-3, updates_per_step=1.0), L, obs)
    if arm == "episodic":
        return rl_arm(Episodic(L, seed), L, obs)
    if arm == "spiking":
        from abi.expand import ExpandAgent
        return ExpandAgent(L, seed, "exd_intero").act
    if arm == "spiking_td":
        from benchmarks.td_q3 import make
        return make("td_intero", seed, L).act
    if arm == "map":
        from abi.mapper import MapAgent
        return MapAgent(L, seed).act
    if arm == "cellmap":
        from abi.cellmap import CellMapAgent
        return CellMapAgent(L, seed).act
    raise ValueError(arm)


def job(j):
    from benchmarks.learnability import make_world
    t0 = time.perf_counter()
    arm, seed, life = j["arm"], j["seed"], j["life"]
    w = make_world("maze", seed, "train")
    obs = w.observe()
    act = make_arm(arm, seed, w, obs)
    mark = None
    for t in range(life):
        if t == life - min(WINDOW, life):
            mark = dict(w.stats)
        obs, _info = w.step(act(obs))                       # info is never passed to the creature
    return dict(j, food_last=w.stats["food_eaten"] - mark["food_eaten"], faints_last=w.stats["faints"] - mark["faints"],
                food_all=w.stats["food_eaten"], faints_all=w.stats["faints"], wall_s=time.perf_counter() - t0)


def table(res):
    seeds = sorted({r["seed"] for r in res})
    by = {(r["arm"], r["seed"]): r for r in res}
    rnd = [by[("random", s)]["food_last"] for s in seeds]
    rows = []
    for arm in ARMS:
        f = [by[(arm, s)]["food_last"] for s in seeds]
        rows.append(dict(arm=arm, food=f, mean_food=float(np.mean(f)),
                         mean_faints=float(np.mean([by[(arm, s)]["faints_last"] for s in seeds])),
                         beats_random=int(sum(a > b for a, b in zip(f, rnd))),
                         works=bool(arm != "random" and all(a > b for a, b in zip(f, rnd)))))
    return sorted(rows, key=lambda r: -r["mean_food"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("smoke", "run"))
    a = ap.parse_args()
    seeds, life = ([900], 3_000) if a.stage == "smoke" else (SEEDS, LIFE)
    jobs = [dict(arm=arm, seed=s, life=life) for arm in ARMS[::-1] for s in seeds]
    run = new_run(f"ten_ways_{a.stage}", vars(a), "")
    res = []
    with mp.Pool(WORKERS) as pool:
        for r in pool.imap_unordered(job, jobs):
            res.append(r)
            print(f"{r['arm']:10s} seed {r['seed']}: food last {r['food_last']:3d} faints last {r['faints_last']:3d} "
                  f"({r['wall_s']:.0f}s)", flush=True)
            write_json(run / "results.json", res)
    t = table(res)
    write_json(run / "table.json", t)
    for r in t:
        print(json.dumps(r))
    print(run)


if __name__ == "__main__":
    main()
