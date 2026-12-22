"""Tolman-0: latent learning (research/PROTOCOL_PREDICT_FIRST.md).

Phase A: PHASE_A steps in the C0 maze with NO food. Then the experimenter puts the animal at a random place
(every arm is told it was carried) and food appears. Phase B: PHASE_B steps; the score is food eaten in phase B.

Arms:  map_A     MapAgent that lived phase A
       map_noA   a new MapAgent with empty memory, in an identical copy of the world at the start of phase B
       lin_A     linear Sarsa(lambda), reward-only (R-abi, no faint flag), learning through A and B
       random    uniform random actions

    python -m benchmarks.tolman0 check                 # no-food mode: nobody can eat; debugging seed 900
    python -m benchmarks.tolman0 run --seeds 700 ... 709
"""
from __future__ import annotations

import argparse
import copy
import json
import multiprocessing as mp
import time

import numpy as np

from common.runlog import new_run, write_json
from common.seeding import stream

PHASE_A, PHASE_B, WORKERS = 20_000, 5_000, 2
AGENT = "map"          # "map": abi.mapper.MapAgent (the registered creature) | "cell": abi.cellmap.CellMapAgent


def agent_class():
    if AGENT == "cell":
        from abi.cellmap import CellMapAgent
        return CellMapAgent
    from abi.mapper import MapAgent
    return MapAgent


def food_off(w):
    w.food_active[:] = False
    w.food_respawn[:] = False


def food_on(w):
    w.food_active[:] = True
    w.food_respawn[:] = True
    w.food_timer[:] = 0


def phase_b(w, act, steps=PHASE_B):
    f0, k0 = w.stats["food_eaten"], w.stats["faints"]
    obs = w.observe()
    for _ in range(steps):
        obs, _ = w.step(act(obs))
    return dict(food=w.stats["food_eaten"] - f0, faints=w.stats["faints"] - k0)


def job(seed: int) -> dict:
    MapAgent = agent_class()
    from baselines.standard_learners import LinearSarsa, encode
    from benchmarks.learnability import Reward, make_world
    from world.config import N_ACTIONS
    t0, out = time.perf_counter(), dict(seed=seed, agent=AGENT)

    # --- the two map arms share phase A and start phase B from identical worlds
    w = make_world("maze", seed, "train")
    food_off(w)
    ag = MapAgent(w.obs_layout, seed)
    obs = w.observe()
    for _ in range(PHASE_A):
        obs, _ = w.step(ag.act(obs))
    assert w.stats["food_eaten"] == 0
    out["map_after_A"] = ag.report()
    food_on(w)
    w.place_agent_random(log=False)
    w2 = copy.deepcopy(w)
    ag.picked_up()
    out["map_A"] = phase_b(w, ag.act)
    out["map_A_report"] = ag.report()
    fresh = MapAgent(w2.obs_layout, seed + 1)
    out["map_noA"] = phase_b(w2, fresh.act)
    out["map_noA_report"] = fresh.report()

    # --- reward-only learner, same schedule
    w = make_world("maze", seed, "train")
    food_off(w)
    L = w.obs_layout
    lin = LinearSarsa(L.size, seed)
    obs = w.observe()
    rew, x = Reward("abi", obs, L), encode(obs, L)
    state = dict(x=x)

    def lin_act(o):                                   # learn from the step just finished, then act
        x2 = encode(o, L)
        if state.get("a") is not None:
            lin.learn(state["x"], state["a"], rew(o, None), x2, False)
        state["x"], state["a"] = x2, lin.act(x2)
        return state["a"]

    for _ in range(PHASE_A):
        obs, _ = w.step(lin_act(obs))
    food_on(w)
    w.place_agent_random(log=False)
    out["lin_A"] = phase_b(w, lin_act)

    # --- random
    w = make_world("maze", seed, "train")
    food_off(w)
    rng = stream(seed, "tolman0.random")
    for _ in range(PHASE_A):
        w.step(int(rng.integers(N_ACTIONS)))
    food_on(w)
    w.place_agent_random(log=False)
    out["random"] = phase_b(w, lambda o: int(rng.integers(N_ACTIONS)))
    out["wall_s"] = time.perf_counter() - t0
    return out


def verdict(res: list[dict]) -> dict:
    s = sorted(res, key=lambda r: r["seed"])
    f = {a: np.array([r[a]["food"] for r in s], float) for a in ("map_A", "map_noA", "lin_A", "random")}

    def paired(a, b):
        d = f[a] - f[b]
        half = 2.2622 * d.std(ddof=1) / np.sqrt(len(d)) if len(d) == 10 else float("nan")
        return dict(wins=int((d > 0).sum()), mean_diff=float(d.mean()), ci=[float(d.mean() - half), float(d.mean() + half)])

    v = dict(seeds=[r["seed"] for r in s], food={a: x.tolist() for a, x in f.items()},
             mean={a: float(x.mean()) for a, x in f.items()},
             vs_noA=paired("map_A", "map_noA"), vs_lin=paired("map_A", "lin_A"))
    v["latent_learning"] = bool(len(s) == 10 and v["vs_noA"]["wins"] >= 8 and v["vs_noA"]["ci"][0] > 0
                                and v["vs_lin"]["wins"] >= 8)
    return v


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("check", "run"))
    ap.add_argument("--seeds", type=int, nargs="+", default=list(range(700, 710)))
    ap.add_argument("--agent", choices=("map", "cell"), default=AGENT)
    a = ap.parse_args()
    globals()["AGENT"] = a.agent                      # note: with a spawn start method the pool would not see this
    if a.stage == "check":                            # oracle/camper-style check of the no-food mode
        from benchmarks.learnability import make_world
        from world.config import EAT, N_ACTIONS
        w = make_world("maze", 900, "train")
        food_off(w)
        rng = np.random.default_rng(0)
        seen_food = 0
        for t in range(5_000):
            o, _ = w.step(EAT if t % 2 else int(rng.integers(N_ACTIONS)))
            seen_food += int(o[w.obs_layout.ray_type].reshape(-1, 8)[:, 6].any()) + int(o[w.obs_layout.smell] > 0.2)
        print("no-food mode, 5000 steps, EAT every other step: eaten", w.stats["food_eaten"], "food seen/smelt", seen_food)
        food_on(w)
        e0 = w.stats["food_eaten"]
        for k in range(len(w.food_x)):                # oracle: put the animal on each food and eat
            w.place_agent(float(w.food_x[k]), float(w.food_y[k]), 0.0)
            w.step(EAT)
        print("food on, oracle eats at each site:", w.stats["food_eaten"] - e0, "of", len(w.food_x))
        return
    run = new_run("tolman0", vars(a), "")
    res = []
    with mp.Pool(WORKERS) as pool:
        for r in pool.imap_unordered(job, a.seeds):
            res.append(r)
            print(json.dumps({k: r[k] for k in ("seed", "map_A", "map_noA", "lin_A", "random", "map_after_A")}), flush=True)
            write_json(run / "results.json", res)
    v = verdict(res)
    write_json(run / "verdict.json", v)
    print(json.dumps(v, indent=1))
    print(run)


if __name__ == "__main__":
    main()
