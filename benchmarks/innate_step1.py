"""Step 1 of research/PROTOCOL_INNATE_PRIOR.md (H2, with deviation D1): choose w_prior on the FROZEN arm only.

Grid w_prior in {0.25, 1, 3, 6} = conditions P0.25 / P1 / P3 / P6 of benchmarks/maze_signal.py (C0 + the prior).
Tuning seeds 100-109, window on decides; no learning arm is run here.
    chosen = lowest mean faints/1k (ties -> smaller value)
    stop   = no value has prior_frozen faints/1k < random on >= 7/10 seeds -> steps 2-3 are not run

    python -m benchmarks.innate_step1                       # the registered run (about 1 h, 2 workers)
    python -m benchmarks.innate_step1 --analyse results/innate_step1/<run>
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
from pathlib import Path

import numpy as np

from benchmarks import maze_signal as ms
from common.runlog import new_run, write_json

SEEDS = list(range(100, 110))
GRID = (0.25, 1.0, 3.0, 6.0)
STEPS = 20_000
WORKERS = 2


def decide(res: list[dict]) -> dict:
    rows = {}
    for v in GRID:
        rs = sorted((r for r in res if r["cond"] == f"P{v:g}"), key=lambda r: r["seed"])
        on = [r["summary"]["on"] for r in rs]
        f, rnd = [m["faints_1k"] for m in on], [m["random_faints_1k"] for m in on]
        rows[v] = dict(faints=f, random=rnd, wins=int(sum(a < b for a, b in zip(f, rnd))), mean=float(np.mean(f)),
                       mean_diff=float(np.mean(np.subtract(f, rnd))), food=float(np.mean([m["food_1k"] for m in on])),
                       dominance=float(np.mean([m["dominance"] for m in on])),
                       bumps=float(np.mean([m["bumps_1k"] for m in on])),
                       off_faints=float(np.mean([r["summary"]["off"]["faints_1k"] for r in rs])),
                       off_wins=int(sum(r["summary"]["off"]["faints_1k"] < r["summary"]["off"]["random_faints_1k"]
                                        for r in rs)))
    chosen = min(GRID, key=lambda v: (rows[v]["mean"], v))
    go = any(rows[v]["wins"] >= 7 for v in GRID)
    return dict(rows={f"{v:g}": rows[v] for v in GRID}, chosen=chosen, steps_2_3_run=go,
                chosen_dominance_above_0_90=rows[chosen]["dominance"] > 0.90)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--analyse", default="")
    a = ap.parse_args()
    if a.analyse:
        res = json.loads((Path(a.analyse) / "results.json").read_text())
    else:
        jobs = [(f"P{v:g}", "exd_frozen", s, STEPS) for v in GRID for s in SEEDS]
        run = new_run("innate_step1", {"grid": GRID, "seeds": SEEDS, "steps": STEPS, "arm": "exd_frozen"}, "step1")
        res = []
        with mp.Pool(WORKERS) as pool:
            for r in pool.imap_unordered(ms.life, jobs):
                r["summary"] = m = ms.summary(r)
                res.append(r)
                on = m["on"]
                print(f"{r['cond']:5s} seed {r['seed']}  faints/1k {on['faints_1k']:.2f} (random "
                      f"{on['random_faints_1k']:.2f})  food/1k {on['food_1k']:.2f}  dominance {on['dominance']:.2f}"
                      f"  ({r['wall_s']:.0f}s)", flush=True)
                write_json(run / "results.json", sorted(res, key=lambda x: (x["cond"], x["seed"])))
        print(run)
    d = decide(res)
    if not a.analyse:
        write_json(run / "decision.json", d)
    print(json.dumps(d, indent=1))


if __name__ == "__main__":
    main()
