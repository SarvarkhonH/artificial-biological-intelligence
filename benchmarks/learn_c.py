"""Line C (learned topological map): baselines.topo.Topo against random, dqn and the hand-written map agent.

One life of 25 000 steps in the C0 maze; score = food eaten in the last 5 000 steps. One process, one life at a time.

    PYTHONPATH=. python -m benchmarks.learn_c --seeds 900 901 902 --arms topo random dqn map
    PYTHONPATH=. python -m benchmarks.learn_c --seeds 900 --life 3000        # crash check

Development seeds are 900-909 only. Seeds 700-899 belong to registered tests: this script refuses them.
"""
from __future__ import annotations

import argparse
import json
import time

import numpy as np

ARMS = ("topo", "random", "dqn", "map")
LIFE, WINDOW = 25_000, 5_000


def job(arm: str, seed: int, life: int = LIFE, **kw) -> dict:
    from benchmarks.learnability import make_world
    t0 = time.perf_counter()
    w = make_world("maze", seed, "train")
    L, obs, agent = w.obs_layout, w.observe(), None
    if arm == "topo":
        from baselines.topo import Topo
        agent = Topo(L, seed, **kw)
        act = agent.act
    elif arm == "random":
        from baselines.random_agent import RandomAgent
        act = RandomAgent(seed).act
    elif arm == "map":
        from abi.mapper import MapAgent
        act = MapAgent(L, seed).act
    elif arm == "dqn":
        import torch
        from baselines.standard_learners import DQN
        from benchmarks.ten_ways import rl_arm
        torch.set_num_threads(1)
        act = rl_arm(DQN(L.size, seed, lr=1e-3, updates_per_step=1.0), L, obs)
    else:
        raise ValueError(arm)
    mark = None
    for t in range(life):
        if t == life - min(WINDOW, life):
            mark = dict(w.stats)
        obs, _info = w.step(act(obs))                     # info is never passed to the creature
    out = dict(arm=arm, seed=seed, food_last=w.stats["food_eaten"] - mark["food_eaten"],
               faints_last=w.stats["faints"] - mark["faints"], food_all=w.stats["food_eaten"],
               faints_all=w.stats["faints"], wall_s=round(time.perf_counter() - t0, 1))
    if agent is not None:
        out["report"] = agent.report()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=list(range(900, 910)))
    ap.add_argument("--arms", nargs="+", default=list(ARMS), choices=ARMS)
    ap.add_argument("--life", type=int, default=LIFE)
    a = ap.parse_args()
    if any(700 <= s <= 899 for s in a.seeds):
        raise SystemExit("seeds 700-899 are reserved for registered tests")
    res = []
    for arm in a.arms:
        for s in a.seeds:
            r = job(arm, s, a.life)
            res.append(r)
            print(json.dumps(r), flush=True)
    print(f"{'seed':>6s} " + " ".join(f"{arm:>7s}" for arm in a.arms))
    for s in a.seeds:
        print(f"{s:6d} " + " ".join(f"{next(r['food_last'] for r in res if r['arm'] == arm and r['seed'] == s):7d}"
                                    for arm in a.arms))
    print(f"{'mean':>6s} " + " ".join(f"{np.mean([r['food_last'] for r in res if r['arm'] == arm]):7.1f}" for arm in a.arms))
    print(f"{'s/life':>6s} " + " ".join(f"{np.mean([r['wall_s'] for r in res if r['arm'] == arm]):7.1f}" for arm in a.arms))


if __name__ == "__main__":
    main()
