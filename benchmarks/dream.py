"""research/PROTOCOL_DREAM.md: dqn vs dqn_replay vs dream, one 25 000-step life, score = food in the last 5 000.

    python -m benchmarks.dream smoke      # seed 900, 5 000-step lives: crash and sanity only
    python -m benchmarks.dream run        # seeds 750-754, each once
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import time

import numpy as np

from benchmarks.ten_ways import LIFE, WINDOW, WORKERS, rl_arm
from common.runlog import new_run, write_json

SEEDS = list(range(750, 755))
ARMS = ("random", "map", "dqn", "dqn_replay", "dream")


def job(j):
    from baselines.standard_learners import DQN
    from benchmarks.learnability import make_world
    t0 = time.perf_counter()
    arm, seed, life = j["arm"], j["seed"], j["life"]
    w = make_world("maze", seed, "train")
    L, obs, extra = w.obs_layout, w.observe(), {}
    learner = None
    if arm == "random":
        from baselines.random_agent import RandomAgent
        act = RandomAgent(seed).act
    elif arm == "map":
        from abi.mapper import MapAgent
        act = MapAgent(L, seed).act
    else:
        if arm == "dream":
            from baselines.dream import Dream
            learner = Dream(L.size, seed, L)
        else:
            learner = DQN(L.size, seed, lr=1e-3, updates_per_step=4.0 if arm == "dqn_replay" else 1.0)
        act = rl_arm(learner, L, obs)
    mark = None
    for t in range(life):
        if t == life - min(WINDOW, life):
            mark = dict(w.stats)
        obs, _info = w.step(act(obs))
    if learner is not None:
        extra = dict(q_updates=learner.n_updates + getattr(learner, "n_imag", 0),
                     model_loss=getattr(learner, "model_loss", None))
    return dict(j, food_last=w.stats["food_eaten"] - mark["food_eaten"], faints_last=w.stats["faints"] - mark["faints"],
                food_all=w.stats["food_eaten"], wall_s=time.perf_counter() - t0, **extra)


def verdict(res):
    seeds = sorted({r["seed"] for r in res})
    f = {a: [next(r["food_last"] for r in res if r["arm"] == a and r["seed"] == s) for s in seeds] for a in ARMS}
    ahead = lambda a, b: int(sum(x > y for x, y in zip(f[a], f[b])))
    return dict(seeds=seeds, food=f, mean={a: float(np.mean(v)) for a, v in f.items()},
                dream_vs_replay=ahead("dream", "dqn_replay"), dream_vs_dqn=ahead("dream", "dqn"),
                model_helps=ahead("dream", "dqn_replay") == len(seeds) == 5,
                dream_beats_dqn=ahead("dream", "dqn") == len(seeds) == 5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("smoke", "run"))
    a = ap.parse_args()
    seeds, life = ([900], 5_000) if a.stage == "smoke" else (SEEDS, LIFE)
    jobs = [dict(arm=arm, seed=s, life=life) for arm in ARMS[::-1] for s in seeds]
    run = new_run(f"dream_{a.stage}", vars(a), "")
    res = []
    with mp.Pool(WORKERS) as pool:
        for r in pool.imap_unordered(job, jobs):
            res.append(r)
            print(json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
            write_json(run / "results.json", res)
    v = verdict(res)
    write_json(run / "verdict.json", v)
    print(json.dumps(v, indent=1))
    print(run)


if __name__ == "__main__":
    main()
