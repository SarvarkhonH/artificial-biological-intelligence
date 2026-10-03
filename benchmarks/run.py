"""Run the rat benchmarks for one agent on several seeds, one process per (seed, test) job.

    python -m benchmarks.run --agent random --tests 1 2 3 4 5 6 7 8 --seeds 5
    python -m benchmarks.run --agent oracle --seeds 5 --quick          # smoke run

Writes results/benchmarks/<agent>/<run>/:
    config.json, raw/test<N>_seed<S>.json (every trial), summary.json (mean +- 95% CI per metric, pass rate).
A test PASSES for an agent when >= 80% of its seeds pass (4 of 5). Rat-Level v1 needs >= 6 of the 7 rat tests
(#5 excluded, D21.4) including #2, #3 and #8.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import json
import math
import time
from multiprocessing import Pool

import numpy as np

from common.runlog import new_run, write_json
from common.seeding import stream
from observatory.development import mean_ci95

PASS_FRACTION = 0.8


def _job(args):
    agent_name, seed, test, quick, run_dir = args
    try:
        import torch
        torch.set_num_threads(1)
    except Exception:
        pass
    from world.config import WorldConfig
    from world.env import World

    from .agents import factory, make_agent
    from .scenarios import SCENARIOS
    t0 = time.perf_counter()
    world = World(WorldConfig(), seed=int(stream(seed, f"bench.world.{test}").integers(0, 2**31 - 1)))
    aseed = int(stream(seed, f"bench.agent.{test}").integers(0, 2**31 - 1))
    agent = make_agent(agent_name, aseed, world.obs_layout, test)
    res = SCENARIOS[test](agent, world=world, seed=seed, quick=quick,
                          factory=factory(agent_name, world.obs_layout, test))
    res["agent"] = agent_name
    res["wall_s"] = time.perf_counter() - t0
    res["life_steps"] = world.t
    write_json(run_dir / "raw" / f"test{test}_seed{seed}.json", res)
    return test, seed, res["metrics"], bool(res["pass"]), res.get("solvable"), res.get("pass_smell_off"), res["wall_s"]


def summarise(agent: str, rows, tests, seeds) -> dict:
    from .scenarios import RAT_LEVEL_REQUIRED, RAT_LEVEL_TESTS, SCENARIOS
    out = {"agent": agent, "seeds": list(seeds), "pass_fraction_required": PASS_FRACTION, "tests": {}}
    for t in tests:
        rs = [r for r in rows if r[0] == t]
        keys = sorted({k for r in rs for k in r[2]})
        metrics = {}
        for k in keys:
            v = np.array([r[2].get(k, float("nan")) for r in rs], dtype=float)
            fin = v[np.isfinite(v)]
            mu, ci = mean_ci95(fin) if len(fin) else (float("nan"), float("nan"))
            metrics[k] = {"mean": mu, "ci95": ci, "n_finite": int(len(fin)), "per_seed": [_j(x) for x in v]}
        passes = [r[3] for r in rs]
        entry = {"name": SCENARIOS[t].__name__, "metrics": metrics, "per_seed_pass": passes,
                 "pass_rate": float(np.mean(passes)), "pass": bool(np.mean(passes) >= PASS_FRACTION),
                 "wall_s_mean": float(np.mean([r[6] for r in rs]))}
        if any(r[4] is not None for r in rs):
            entry["solvable_rate"] = float(np.mean([bool(r[4]) for r in rs]))
        if any(r[5] is not None for r in rs):
            entry["pass_rate_smell_off"] = float(np.mean([bool(r[5]) for r in rs]))
        if t == 5:
            entry["beyond_rat"] = True
        out["tests"][str(t)] = entry
    passed = [t for t in RAT_LEVEL_TESTS if str(t) in out["tests"] and out["tests"][str(t)]["pass"]]
    out["rat_level_v1"] = {"rat_tests_passed": passed, "rat_tests_run": [t for t in RAT_LEVEL_TESTS if t in tests],
                           "claim": bool(len(passed) >= 6 and all(t in passed for t in RAT_LEVEL_REQUIRED))}
    return out


def _j(x):
    return None if not math.isfinite(x) else float(x)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=True, choices=("random", "smell", "oracle"))
    ap.add_argument("--tests", type=int, nargs="+", default=list(range(1, 9)))
    ap.add_argument("--seeds", type=int, default=5, help="number of public dev seeds")
    ap.add_argument("--hidden", action="store_true", help="use hidden seeds (Evaluator only)")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    from .seeds import dev_seeds, hidden_seeds
    seeds = hidden_seeds()[:a.seeds] if a.hidden else dev_seeds(a.seeds)
    cfg = dict(agent=a.agent, tests=a.tests, seeds="hidden" if a.hidden else seeds, quick=a.quick)
    run_dir = new_run(f"benchmarks/{a.agent}", cfg, a.tag)
    (run_dir / "raw").mkdir(exist_ok=True)
    jobs = [(a.agent, s, t, a.quick, run_dir) for t in a.tests for s in seeds]
    jobs.sort(key=lambda j: -{1: 3, 4: 3, 8: 3, 6: 2, 7: 2}.get(j[2], 1))   # long jobs first
    t0 = time.perf_counter()
    with Pool(min(a.workers, len(jobs))) as pool:
        rows = []
        for r in pool.imap_unordered(_job, jobs):
            rows.append(r)
            print(f"  test {r[0]} seed {r[1]}: pass={r[3]}  ({r[6]:.0f}s)", flush=True)
    summ = summarise(a.agent, rows, a.tests, seeds if not a.hidden else list(range(len(seeds))))
    summ["wall_s_total"] = time.perf_counter() - t0
    summ["command"] = "python -m benchmarks.run " + " ".join(
        [f"--agent {a.agent}", "--tests " + " ".join(map(str, a.tests)), f"--seeds {a.seeds}"]
        + (["--quick"] if a.quick else []) + (["--hidden"] if a.hidden else []))
    write_json(run_dir / "summary.json", summ)
    print(f"\n{a.agent}: {run_dir}")
    for t, e in summ["tests"].items():
        print(f"  #{t} {e['name']:<18} pass_rate={e['pass_rate']:.2f}  pass={e['pass']}")
    print(f"  Rat-Level v1 claim: {summ['rat_level_v1']['claim']}")


if __name__ == "__main__":
    main()
