"""learn-b: a recurrent Q-learner (baselines/recurrent.py) against random, dqn and the hand-written map.

One 25 000-step life in the C0 maze; score = food eaten in the last 5 000 steps. Development seeds 900-909 only.

    PYTHONPATH=. python -m benchmarks.learn_b --seeds 900 901 --arms recurrent random dqn map
    PYTHONPATH=. python -m benchmarks.learn_b --seeds 900 --arms recurrent --set AUX=0.0     # an ablation
"""
from __future__ import annotations

import argparse
import json
import time

LIFE, WINDOW = 25_000, 5_000
ARMS = ("recurrent", "random", "dqn", "map")


def job(arm: str, seed: int, life: int = LIFE, over: dict | None = None) -> dict:
    from benchmarks.learnability import make_world
    t0 = time.perf_counter()
    w = make_world("maze", seed, "train")
    L, obs, learner = w.obs_layout, w.observe(), None
    if arm == "random":
        from baselines.random_agent import RandomAgent
        act = RandomAgent(seed).act
    elif arm == "map":
        from abi.mapper import MapAgent
        act = MapAgent(L, seed).act
    elif arm == "dqn":
        from baselines.standard_learners import DQN
        from benchmarks.ten_ways import rl_arm
        act = rl_arm(DQN(L.size, seed, lr=1e-3), L, obs)
    elif arm == "recurrent":
        from baselines.recurrent import Recurrent
        learner = Recurrent(L, seed, **(over or {}))
        act = learner.act
    else:
        raise ValueError(arm)
    mark, quarters = None, []
    for t in range(life):
        if t == life - min(WINDOW, life):
            mark = dict(w.stats)
        if t % WINDOW == 0:
            quarters.append(w.stats["food_eaten"])
        obs, _info = w.step(act(obs))                 # info is never given to the creature
    quarters.append(w.stats["food_eaten"])
    out = dict(arm=arm, seed=seed, food_last=w.stats["food_eaten"] - mark["food_eaten"],
               faints_last=w.stats["faints"] - mark["faints"], food_all=w.stats["food_eaten"],
               food_by_5k=[b - a for a, b in zip(quarters, quarters[1:])], wall_s=round(time.perf_counter() - t0, 1))
    if learner is not None:
        out.update(updates=learner.n_updates, q_loss=round(learner.q_loss, 5), aux_loss=round(learner.aux_loss, 5))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=list(range(900, 910)))
    ap.add_argument("--arms", nargs="+", default=list(ARMS), choices=ARMS)
    ap.add_argument("--life", type=int, default=LIFE)
    ap.add_argument("--set", nargs="*", default=[], help="Recurrent overrides, e.g. AUX=0.0 HIDDEN=64")
    a = ap.parse_args()
    assert all(900 <= s <= 909 for s in a.seeds), "development seeds are 900-909; 700-899 are reserved"
    over = {k: json.loads(v) for k, v in (kv.split("=") for kv in a.set)}
    res = []
    for arm in a.arms:
        for s in a.seeds:
            res.append(job(arm, s, a.life, over if arm == "recurrent" else None))
            print(json.dumps(res[-1]), flush=True)
    print("\narm        " + " ".join(f"{s:>4d}" for s in a.seeds) + "   mean  s/life")
    for arm in a.arms:
        rs = [r for r in res if r["arm"] == arm]
        f = [r["food_last"] for r in rs]
        print(f"{arm:<10s} " + " ".join(f"{v:>4d}" for v in f)
              + f"  {sum(f) / len(f):5.1f}  {sum(r['wall_s'] for r in rs) / len(rs):6.1f}")


if __name__ == "__main__":
    main()
