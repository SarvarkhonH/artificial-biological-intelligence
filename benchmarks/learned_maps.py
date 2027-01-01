"""research/PROTOCOL_LEARNED_MAPS.md.   python -m benchmarks.learned_maps {smoke|run} [--arms ...]"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import time

import numpy as np

from benchmarks.ten_ways import WORKERS, rl_arm
from common.runlog import new_run, write_json

SEEDS = list(range(780, 800))
SEEDS2 = list(range(800, 820))                  # research/PROTOCOL_TOPO2.md
ARMS2 = ("random", "map", "dqn", "topo", "topo2")
SEEDS3 = list(range(820, 840))                  # research/PROTOCOL_NOISE.md
ARMS3 = ("random", "map", "dqn", "topo2", "topo3")
SEEDS4 = list(range(840, 860))                  # research/PROTOCOL_ARENA.md
ARMS4 = ("random", "map", "dqn", "topo3")
SEEDS7 = list(range(760, 780))                  # research/PROTOCOL_TOPO9.md (760-779 were registered once, withdrawn, never run)
ARMS7 = ("random", "dqn", "topo7", "topo9")
SEEDS8 = list(range(710, 720)) + list(range(730, 740))   # research/PROTOCOL_TOPO11.md (never used before)
ARMS8 = ("random", "dqn", "topo9", "topo11")
SEEDS9 = list(range(1000, 1020))                # research/PROTOCOL_TOPO12.md (a new range, never used)
ARMS9 = ("random", "dqn", "topo9", "topo11", "topo12")
SEEDS10 = list(range(1100, 1160))               # research/PROTOCOL_SIXTY.md (a new range, never used)
ARMS10 = ("random", "dqn", "topo9", "topo12")
SEEDS11 = list(range(1200, 1240))               # research/PROTOCOL_BIG.md (a new range, never used)
ARMS11 = ("random", "map", "dqn", "topo12")
SEEDS12 = list(range(1300, 1340))               # research/PROTOCOL_TOUR.md (a new range, never used)
ARMS12 = ("random", "oracle", "dqn", "topo12")
SEEDS6 = list(range(880, 900))                  # research/PROTOCOL_TOPO7.md
ARMS6 = ("random", "dqn", "topo3", "topo7")
SEEDS5 = list(range(860, 880))                  # research/PROTOCOL_SLIP.md
PHASE1, PHASE2, WINDOW = 25_000, 10_000, 5_000
ARMS = ("random", "map", "dqn", "tab", "topo")


def make_arena(seed):
    """The C0 world with the maze swapped for an open arena with scattered blocks: same size, physics, senses,
    3 food sites, 3 hazards, 6 landmarks (WorldConfig defaults; obstacle density 0.12)."""
    from benchmarks import maze_signal as ms
    from common.seeding import stream
    from world.env import World
    from world.generate import generate
    cfg = ms.world_config("C0")
    cfg.kind = "arena"
    lay = generate(cfg, stream(seed, "learned_maps.arena.layout"))
    cfg.senses.smell_enabled = True
    wseed = int(stream(seed, "learned_maps.arena.world").integers(0, 2**31 - 1))
    return World(cfg, seed=wseed, layout=lay.copy())


def make_big(seed, kind):
    """A world four times the area: 30x30 cells, with twice the food sites, hazards and landmarks (6, 6, 12);
    body, senses, physics and regrowth as in C0. kind: "maze" or "arena"."""
    from benchmarks import maze_signal as ms
    from common.seeding import stream
    from world.env import World
    from world.generate import generate
    cfg = ms.world_config("C0")
    cfg.kind, cfg.width, cfg.height = kind, 30, 30
    cfg.n_food, cfg.n_hazards, cfg.n_landmarks = 6, 6, 12
    lay = generate(cfg, stream(seed, f"learned_maps.big.{kind}.layout"))
    cfg.senses.smell_enabled = True
    wseed = int(stream(seed, f"learned_maps.big.{kind}.world").integers(0, 2**31 - 1))
    return World(cfg, seed=wseed, layout=lay.copy())


def make_act(arm, L, seed, obs):
    if arm == "random":
        from baselines.random_agent import RandomAgent
        return RandomAgent(seed).act
    if arm == "map":
        from abi.mapper import MapAgent
        return MapAgent(L, seed).act
    if arm == "dqn":
        from baselines.standard_learners import DQN
        return rl_arm(DQN(L.size, seed, lr=1e-3), L, obs)
    if arm == "tab":
        from baselines.tabular_model import TabularModel
        return TabularModel(L, seed).act
    if arm == "topo":
        from baselines.topo import Topo
        return Topo(L, seed).act
    if arm == "topo2":
        from baselines.topo import Topo
        return Topo(L, seed, tour=True).act
    if arm == "topo3":                                   # topo2 + learns its own sensor jitter before it starts
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12).act
    if arm == "topo4":                                   # topo3 + "same" means most rays agree, and a robust first look-around
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, robust=0.85).act
    if arm == "topo5":                                   # topo3 + only the robust first look-around
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, spin=True).act
    if arm == "topo6":                                   # topo5 + a look-around that does not close is retried once, then accepted
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, spin=True, accept=True).act
    if arm == "topo7":                                   # topo6, but it finds out by itself whether its look-arounds close
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, spin=True, accept="learn").act
    if arm.startswith("topo8"):                          # topo7 + an expected view is met when most rays agree (unsteady body only)
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, spin=True, accept="learn", expect=float(arm.split("_")[1]) if "_" in arm else 0.7).act
    if arm.startswith("topo9"):                          # topo7 + the look-around period is learned from spins at several spots
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, spin=True, accept="learn", spots=int(arm.split("_")[1]) if "_" in arm else 5).act
    if arm == "topo10":                                  # topo9 + food-seeking that turns back, gives up when blocked, and learns its eating range
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, spin=True, accept="learn", spots=5, hunt2=True).act
    if arm == "topo11":                                  # topo10 + tries a source early when getting hungry beside it
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, spin=True, accept="learn", spots=5, hunt2=True, probe=True).act
    if arm == "topo9p":                                  # topo9 + only that probing
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, spin=True, accept="learn", spots=5, probe=True).act
    if arm == "topo12":                                  # topo11's food-seeking and probing only if it found its own body steady
        from baselines.topo import Topo
        return Topo(L, seed, tour=True, calibrate=12, spin=True, accept="learn", spots=5, hunt2=True, probe=True, steady_only=True).act
    if arm == "recurrent":
        from baselines.recurrent import Recurrent
        return Recurrent(L, seed).act
    raise ValueError(arm)


def job(j):
    from benchmarks.learnability import make_world
    t0 = time.perf_counter()
    arm, seed, p1, p2 = j["arm"], j["seed"], j["p1"], j["p2"]
    sigma = j.get("sigma", 0.0)                           # sensor noise on every ray distance (units of max range)
    from common.seeding import stream
    nrng = stream(seed, "sensor_noise")
    win = min(WINDOW, p1, p2)
    wk = j.get("world")
    w = make_big(seed, wk[3:]) if wk in ("bigmaze", "bigarena") else make_arena(seed) if wk == "arena" else make_world("maze", seed, "train")
    if j.get("regrow"):                                   # eaten food stays away this long (default 300)
        w.set_respawn(int(j["regrow"]))
    L = w.obs_layout

    def noisy(o):
        if sigma:
            o = o.copy()
            o[L.ray_dist] = np.clip(o[L.ray_dist] + nrng.normal(0.0, sigma, L.n_rays), 0.0, 1.0)
        return o
    slip = j.get("slip", 0.0)                             # motor noise: each step and each turn is off by N(0, slip) of its size
    mrng = stream(seed, "motor_noise")
    step0, turn0 = w.cfg.physics.step_size, w.cfg.physics.turn_angle

    def wobble():
        if slip:
            w.cfg.physics.step_size = step0 * (1.0 + mrng.normal(0.0, slip))
            w.cfg.physics.turn_angle = turn0 * (1.0 + mrng.normal(0.0, slip))
    obs = noisy(w.observe())
    if arm == "oracle":                                   # privileged: reads the world; only to show the world is solvable
        from benchmarks.oracle import Oracle, OracleConfig
        act = Oracle(w, OracleConfig(map_mode="full", food_mode="omniscient"), seed=seed).act
    else:
        act = make_act(arm, L, seed, obs)
    n_sites = len(w.food_active)
    eaten_at = np.zeros(n_sites, int)                     # in the S1 window
    marks = {}
    for t in range(p1 + p2):
        if t in (p1 - win, p1, p1 + p2 - win):
            marks[t] = dict(w.stats)
        if t == p1:
            k = int(np.argmax(eaten_at))                  # the favourite site disappears for good
            w.food_active[k] = False
            w.food_respawn[k] = False
        before = w.food_active.copy()
        n0 = w.stats["food_eaten"]
        wobble()
        obs, _info = w.step(act(obs))
        obs = noisy(obs)
        if p1 - win <= t < p1 and w.stats["food_eaten"] > n0:
            eaten_at[np.flatnonzero(before & ~w.food_active)[0]] += 1
    d = lambda a, b, key: (b[key] - a[key])
    end = w.stats
    period = getattr(getattr(act, "__self__", None), "K", None)   # what the creature took for a full round (12 is the truth)
    return dict(j, period=period, s1=d(marks[p1 - win], marks[p1], "food_eaten"), s2=d(marks[p1 + p2 - win], end, "food_eaten"),
                faints1=d(marks[p1 - win], marks[p1], "faints"), faints2=d(marks[p1 + p2 - win], end, "faints"),
                sites1=int((eaten_at > 0).sum()), removed=k, food_all=end["food_eaten"], wall_s=time.perf_counter() - t0)


def verdict(res, arms):
    seeds = sorted({r["seed"] for r in res})
    get = lambda a, key: np.array([next(r[key] for r in res if r["arm"] == a and r["seed"] == s) for s in seeds], float)
    idx = np.random.default_rng(0).integers(0, len(seeds), (10_000, len(seeds)))

    def diff(a, b, key):
        x = get(a, key) - get(b, key)
        lo, hi = np.percentile(x[idx].mean(1), [2.5, 97.5])
        return dict(mean=float(x.mean()), lo=float(lo), hi=float(hi), ahead=bool(lo > 0), behind=bool(hi < 0))
    out = dict(seeds=seeds, arms=list(arms))
    for key in ("s1", "s2", "faints1", "faints2", "sites1", "food_all"):
        out[key] = {a: get(a, key).tolist() for a in arms}
        out[key + "_mean"] = {a: float(get(a, key).mean()) for a in arms}
    out["diff"] = {f"{a}-{b}:{key}": diff(a, b, key) for key in ("s1", "s2") for b in ("random", "dqn", "map", "topo", "topo2", "topo3", "topo7", "topo9", "topo11", "oracle") if b in arms
                   for a in arms if a != b and not (b != "random" and a == "random") and not (a == "dqn" and b == "map") and not (b == "topo" and a != "topo2")
                   and not (b == "topo2" and a != "topo3") and not (a == "topo" and b == "topo2")
                   and not (b == "topo3" and a != "topo7")
                   and not (b == "topo7" and a != "topo9")
                   and not (b == "topo9" and a not in ("topo11", "topo12"))
                   and not (b == "topo11" and a != "topo12") and a != "oracle" and not (b == "oracle" and a not in ("topo12", "dqn"))}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("smoke", "run", "run2", "run3", "run4", "run5", "run6", "run7", "run8", "run9", "run10", "run11", "run12"))
    ap.add_argument("--arms", nargs="+", default=list(ARMS))
    ap.add_argument("--seeds", nargs="+", type=int)
    ap.add_argument("--sigma", type=float, default=0.0)
    ap.add_argument("--world", choices=("maze", "arena", "bigmaze", "bigarena"), default="maze")
    ap.add_argument("--slip", type=float, default=0.0)
    ap.add_argument("--regrow", type=int, default=0)
    a = ap.parse_args()
    seeds, p1, p2 = ([900], 6_000, 3_000) if a.stage == "smoke" else (a.seeds or SEEDS, PHASE1, PHASE2)
    if a.stage == "run2":
        seeds, a.arms = SEEDS2, list(ARMS2)
    if a.stage == "run4":
        assert a.sigma in (0.0, 0.005)
        seeds, a.arms, a.world = SEEDS4, list(ARMS4), "arena"
    if a.stage == "run5":
        assert a.sigma == 0.005 and a.slip in (0.03, 0.1)
        seeds, a.arms = SEEDS5, list(ARMS4)
    if a.stage == "run6":
        assert a.sigma == 0.005 and a.slip in (0.0, 0.1)
        seeds, a.arms = SEEDS6, list(ARMS6)
    if a.stage == "run7":
        assert a.sigma == 0.005 and a.slip in (0.0, 0.1)
        seeds, a.arms = SEEDS7, list(ARMS7)
    if a.stage == "run8":
        assert a.sigma == 0.005 and a.slip in (0.0, 0.1)
        seeds, a.arms = SEEDS8, list(ARMS8)
    if a.stage == "run9":
        assert a.sigma == 0.005 and a.slip in (0.0, 0.1)
        seeds, a.arms = SEEDS9, list(ARMS9)
    if a.stage == "run10":
        assert a.sigma == 0.005 and a.slip in (0.0, 0.1)
        seeds, a.arms = SEEDS10, list(ARMS10)
    if a.stage == "run11":
        assert a.sigma == 0.005 and a.slip == 0.0 and a.world in ("bigmaze", "bigarena")
        seeds, a.arms = SEEDS11, list(ARMS11)
    if a.stage == "run12":
        assert a.sigma == 0.005 and a.slip == 0.0 and a.regrow == 600 and a.world in ("maze", "arena")
        seeds, a.arms = SEEDS12, list(ARMS12)
    if a.stage == "run3":
        assert a.sigma in (0.005, 0.02)
        seeds, a.arms = SEEDS3, list(ARMS3)
    assert a.stage == "smoke" or a.seeds is None or all(900 <= x <= 999 for x in a.seeds), "only dev seeds may be named"
    jobs = [dict(arm=arm, seed=s, p1=p1, p2=p2, sigma=a.sigma, world=a.world, slip=a.slip, regrow=a.regrow) for arm in a.arms[::-1] for s in seeds]
    run = new_run(f"learned_maps_{a.stage}" + (f"_s{a.sigma}" if a.sigma else "") + ("_" + a.world if a.world != "maze" else "") + (f"_slip{a.slip}" if a.slip else "") + (f"_regrow{a.regrow}" if a.regrow else ""), vars(a), "")
    res = []
    with mp.Pool(WORKERS) as pool:
        for r in pool.imap_unordered(job, jobs):
            res.append(r)
            print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
            write_json(run / "results.json", res)
    v = verdict(res, a.arms)
    write_json(run / "verdict.json", v)
    print(json.dumps({k: v[k] for k in v if k.endswith("_mean")}, indent=1))
    print(run)


if __name__ == "__main__":
    main()
