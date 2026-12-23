"""TabularModel against random, DQN and the hand-written map agent: one 25 000-step life in the maze.

    PYTHONPATH=. python -m benchmarks.learn_a --seeds 900-909                 # all four arms, one process
    PYTHONPATH=. python -m benchmarks.learn_a --seeds 900-902 --arms tab --set hist=1

Score = food eaten in the last 5 000 steps. Development seeds are 900-909 only; 700-899 are refused.
"""
from __future__ import annotations

import argparse
import json
import time

import numpy as np

LIFE, WINDOW = 25_000, 5_000
ARMS = ("tab", "random", "dqn", "map")


def job(arm: str, seed: int, life: int = LIFE, kw: dict | None = None) -> dict:
    from benchmarks.learnability import make_world
    if 700 <= seed <= 899:
        raise SystemExit("seeds 700-899 are reserved for registered tests")
    t0 = time.perf_counter()
    w = make_world("maze", seed, "train")
    L, obs, extra = w.obs_layout, w.observe(), {}
    agent = None
    if arm == "tab":
        from baselines.tabular_model import TabularModel
        agent = TabularModel(L, seed, **(kw or {}))
        act = agent.act
    elif arm == "random":
        from baselines.random_agent import RandomAgent
        act = RandomAgent(seed).act
    elif arm == "map":
        from abi.mapper import MapAgent
        act = MapAgent(L, seed).act
    elif arm == "dqn":
        from baselines.standard_learners import DQN
        from benchmarks.ten_ways import rl_arm
        act = rl_arm(DQN(L.size, seed, lr=1e-3, updates_per_step=1.0), L, obs)
    else:
        raise ValueError(arm)
    mark, quarters, last = None, [], 0
    for t in range(life):
        if t == life - min(WINDOW, life):
            mark = dict(w.stats)
        obs, _info = w.step(act(obs))                            # info is never passed to the creature
        if (t + 1) % WINDOW == 0:
            quarters.append(w.stats["food_eaten"] - last)
            last = w.stats["food_eaten"]
    if agent is not None:
        extra = dict(states=len(agent.ids), edges=agent.n_e)
    return dict(arm=arm, seed=seed, food_last=w.stats["food_eaten"] - mark["food_eaten"],
                faints_last=w.stats["faints"] - mark["faints"], food_all=w.stats["food_eaten"],
                faints_all=w.stats["faints"], per_5k=quarters, wall_s=round(time.perf_counter() - t0, 1), **extra)


def parse_seeds(s: str) -> list[int]:
    out = []
    for part in s.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="900-909")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--life", type=int, default=LIFE)
    ap.add_argument("--set", nargs="*", default=[], help="TabularModel settings, e.g. hist=1 beta=0.05")
    a = ap.parse_args()
    kw = {k: json.loads(v) for k, v in (kv.split("=") for kv in a.set)}
    seeds, arms, res = parse_seeds(a.seeds), a.arms.split(","), {}
    for arm in arms:
        for s in seeds:
            r = job(arm, s, a.life, kw if arm == "tab" else None)
            res[(arm, s)] = r
            print(json.dumps(r), flush=True)
    print("seed  " + " ".join(f"{arm:>6s}" for arm in arms))
    for s in seeds:
        print(f"{s:4d}  " + " ".join(f"{res[(arm, s)]['food_last']:6d}" for arm in arms))
    print("mean  " + " ".join(f"{np.mean([res[(arm, s)]['food_last'] for s in seeds]):6.1f}" for arm in arms))


if __name__ == "__main__":
    main()
