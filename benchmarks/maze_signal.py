"""Runner for research/PROTOCOL_MAZE_SIGNAL.md (9d0cadb): the maze agent under single-factor conditions C0-C7.

Same life as benchmarks/rung1.py (same worlds, layouts, seeds, order of random draws, 20 000 steps per window,
window "on" then "off"); C0 must give rung1's numbers exactly (tests/test_maze_signal.py). Added, read-only:
probes E (eat when food in reach) and N (steps from food coming into view to eating it), raw dopamine by source.

    python -m benchmarks.maze_signal --conds C0 --seeds 100 101 102 103 104 105 106 107 108 109 --workers 2
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time
from dataclasses import replace

import numpy as np

from common.runlog import new_run, write_json
from common.seeding import stream

QUARTERS = 4
ARMS = ("exd_intero", "exd_frozen")
# exactly one factor differs from C0, except C7 (= C3 + C6, read as an interaction only)
CONDITIONS = {
    "C0": {},
    "C1": {"world": {"bump_pain": 0.0}},
    "C2": {"bump_dip": False},
    "C3": {"extra_food": 9},
    "C4": {"cfg": {"da_pain": 0.0}},
    "C5": {"cfg": {"da_food": 0.0}},
    "C6": {"cfg": {"tau_c": 2000.0}},
    "C7": {"extra_food": 9, "cfg": {"tau_c": 2000.0}},
    # research/PROTOCOL_INNATE_PRIOR.md (H2) step-1 grid: C0 + the innate visual-taxis prior (D1), nothing else
    **{f"P{v:g}": {"prior": v} for v in (0.25, 1.0, 3.0, 6.0)},
}


def world_config(cond: str):
    from world.config import WorldConfig
    wc = WorldConfig()
    for k, v in CONDITIONS[cond].get("world", {}).items():
        setattr(wc.physics, k, v)
    return wc


def make_agent(cond: str, arm: str, aseed: int, obs_layout):
    from abi import expand
    from abi.agent_ba import D3
    c = CONDITIONS[cond]
    return expand.ExpandAgent(obs_layout, aseed, arm, cfg=replace(D3, **c.get("cfg", {})),
                              bump_dip=c.get("bump_dip", True), prior=c.get("prior", 0.0))


def layout(cond: str, seed: int, tag: str):
    """C0 layout; C3/C7 add `extra_food` food cells on floor that is neither food nor hazard (own stream)."""
    from world.generate import floor_cells, generate
    lay = generate(world_config(cond), stream(seed, f"bench.1.layout.{tag}"))
    n = CONDITIONS[cond].get("extra_food", 0)
    if n:
        fl = floor_cells(lay.grid)
        taken = {tuple(c) for c in lay.food_cells.tolist()}
        free = np.array([c for c in fl.tolist() if tuple(c) not in taken and not lay.hazard[c[1], c[0]]])
        pick = stream(seed, f"signal.extra_food.{tag}").choice(len(free), n, replace=False)
        lay.food_cells = np.concatenate([lay.food_cells, free[pick].astype(np.int64)])
    return lay


def _live_quarters(agent, world, steps: int) -> list[dict]:
    """rung1._live_quarters plus read-only probes. No extra world.observe() (it draws smell noise)."""
    from world.config import EAT, FORWARD, N_TYPES, T_FOOD, TURN_LEFT, TURN_RIGHT
    L = world.obs_layout
    nr = L.n_rays
    centre = (nr - 1) / 2
    out, q = [], steps // QUARTERS
    obs = world.observe()
    info, seen_prev, t_seen = None, False, None
    for _ in range(QUARTERS):
        s0 = dict(world.stats)
        reach = reach_eat = sightings = vis_steps = dom_steps = 0
        nav = []
        for _ in range(q):
            agent._info = info
            in_reach = world._food_in_reach() >= 0
            vis = bool(obs[L.ray_type].reshape(-1, N_TYPES)[:, T_FOOD].any())
            if vis and not seen_prev and t_seen is None:
                t_seen, sightings = world.t, sightings + 1
            seen_prev = vis
            a = agent.act(obs)
            if vis:                                   # H2 dominance probe (D1): nearest visible food ray's pool
                food = np.flatnonzero(obs[L.ray_type].reshape(-1, N_TYPES)[:, T_FOOD] > 0.5)
                j = food[np.argmin(obs[L.ray_dist][food])]
                pref = TURN_LEFT if j < centre - 1.5 else TURN_RIGHT if j > centre + 1.5 else FORWARD
                vis_steps += 1
                dom_steps += int(a == pref)
            if in_reach:
                reach += 1
                reach_eat += int(a == EAT)
            obs, info = world.step(a)
            if info["ate"] and t_seen is not None:
                nav.append(world.t - t_seen)
                t_seen = None
            if info["fainted"]:
                t_seen, seen_prev = None, False
        d = {k: world.stats[k] - s0[k] for k in ("faints", "food_eaten", "bumps", "hazard_steps", "eat_misses")}
        out.append(dict(faints=d["faints"], food=d["food_eaten"], bumps=d["bumps"], hazard_steps=d["hazard_steps"],
                        eat_misses=d["eat_misses"], reach_steps=reach, reach_eat=reach_eat, sightings=sightings,
                        nav_steps=nav, vis_steps=vis_steps, dom_steps=dom_steps))
    return out


def life(job) -> dict:
    cond, arm, seed, steps = job
    from baselines.random_agent import RandomAgent
    from benchmarks.scenarios import enter, live, set_smell
    from world.env import World
    t0 = time.perf_counter()
    wseed = int(stream(seed, "bench.world.1").integers(0, 2**31 - 1))
    aseed = int(stream(seed, "bench.agent.1").integers(0, 2**31 - 1))
    world = World(world_config(cond), seed=wseed)
    agent = make_agent(cond, arm, aseed, world.obs_layout)
    world.set_respawn(world_config(cond).physics.respawn_delay)
    res = {"cond": cond, "arm": arm, "seed": seed, "steps": steps}
    for smell in (True, False):
        tag = "on" if smell else "off"
        lay = layout(cond, seed, tag)
        set_smell(world, smell)
        enter(world, lay)
        raw0 = {k: list(v) for k, v in agent.raw_da.items()}
        pos0, neg0 = agent.da_pos, agent.da_neg
        quarters = _live_quarters(agent, world, steps)
        rw = World(world_config(cond), seed=seed, layout=lay.copy())
        rw.cfg.senses.smell_enabled = smell
        live(RandomAgent(seed), rw, steps)
        raw = {k: [v[0] - raw0.get(k, [0, 0.0])[0], v[1] - raw0.get(k, [0, 0.0])[1]] for k, v in agent.raw_da.items()}
        res[tag] = dict(quarters=quarters, faints=sum(x["faints"] for x in quarters),
                        food=sum(x["food"] for x in quarters), random_faints=rw.stats["faints"],
                        random_food=rw.stats["food_eaten"], raw_da=raw,
                        da_after_baseline=[agent.da_pos - pos0, agent.da_neg - neg0], report=agent.report(),
                        n_food_cells=int(len(lay.food_cells)))
    res["wall_s"] = time.perf_counter() - t0
    return res


def summary(r: dict) -> dict:
    k, kq = 1000 / r["steps"], 1000 / (r["steps"] // QUARTERS)
    out = {}
    for tag in ("on", "off"):
        w, qs = r[tag], r[tag]["quarters"]
        fw = sum(x["food"] for x in qs) or 0
        out[tag] = dict(
            faints_1k=w["faints"] * k, food_1k=w["food"] * k, random_faints_1k=w["random_faints"] * k,
            bumps_1k=sum(x["bumps"] for x in qs) * k, eat_misses_1k=sum(x["eat_misses"] for x in qs) * k,
            bumps_per_forward=sum(x["bumps"] for x in qs) / max(w["report"]["actions"][0], 1),
            faints_q=[x["faints"] * kq for x in qs], food_q=[x["food"] * kq for x in qs],
            E_q=[x["reach_eat"] / x["reach_steps"] if x["reach_steps"] else None for x in qs],
            N_q=[float(np.mean(x["nav_steps"])) if x["nav_steps"] else None for x in qs],
            raw_da_1k={s: [n * k, v * k] for s, (n, v) in w["raw_da"].items()}, food_events=fw,
            dominance=sum(x.get("dom_steps", 0) for x in qs) / max(sum(x.get("vis_steps", 0) for x in qs), 1),
            prior_w_ratio=w["report"].get("prior_w_ratio"))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--conds", nargs="+", required=True, choices=list(CONDITIONS))
    ap.add_argument("--arms", nargs="+", default=list(ARMS), choices=list(ARMS))
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--steps", type=int, default=20_000)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    if any(0 <= s <= 9 for s in a.seeds):
        raise SystemExit("evaluation seeds 0-9 are not run under PROTOCOL_MAZE_SIGNAL.md")
    if a.workers > 2:
        raise SystemExit("at most 2 worker processes (repository rule 6)")
    jobs = [(c, arm, s, a.steps) for c in a.conds for arm in a.arms for s in a.seeds]
    jobs.sort(key=lambda j: j[1] != "exd_intero")          # slow (learning) lives first
    run = new_run("maze_signal", vars(a), a.tag)
    res = []
    with mp.Pool(min(a.workers, len(jobs))) as pool:
        for r in pool.imap_unordered(life, jobs):
            r["summary"] = m = summary(r)
            res.append(r)
            on = m["on"]
            print(f"{r['cond']} {r['arm']:10s} seed {r['seed']:3d}  faints/1k on {on['faints_1k']:.2f} "
                  f"(random {on['random_faints_1k']:.2f}) off {m['off']['faints_1k']:.2f}  food/1k on "
                  f"{on['food_1k']:.2f}  bumps/1k {on['bumps_1k']:.0f}  q [{' '.join(f'{x:.1f}' for x in on['faints_q'])}]"
                  f"  ({r['wall_s']:.0f}s)", flush=True)
            write_json(run / "results.json", sorted(res, key=lambda x: (x["cond"], x["arm"], x["seed"])))
    print(run)


if __name__ == "__main__":
    main()
