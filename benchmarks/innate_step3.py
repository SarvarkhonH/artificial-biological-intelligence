"""Step 3 of research/PROTOCOL_INNATE_PRIOR.md (H2): evaluation, ONCE, seeds 0-9, both arms, w_prior = 3 (step 1).

Criteria (window on, seeds 0-9 only), exactly as registered:
    (a) prior_frozen faints/1k < random on >= 8/10 seeds, mean difference < 0
    (b) prior_learn faints/1k < prior_frozen on >= 7/10 seeds, mean paired difference < 0
        secondary: >= 8/10 and the paired 95% t-interval (df 9, t = 2.2622) excludes 0
        floor fallback: if prior_frozen mean faints/1k < 0.5, (b) is judged on food/1k (learn > frozen)
    (c) prior_learn food/1k > prior_frozen on >= 7/10 seeds
Refuses to run if an earlier results/innate_step3 run exists.

    python -m benchmarks.innate_step3
    python -m benchmarks.innate_step3 --analyse results/innate_step3/<run>
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
from pathlib import Path

import numpy as np

from benchmarks import maze_signal as ms
from common.runlog import RESULTS, new_run, write_json

SEEDS = list(range(10))
COND = "P3"
STEPS = 20_000
WORKERS = 2
T975_DF9 = 2.2622


def _ci(d):
    d = np.asarray(d, float)
    h = T975_DF9 * d.std(ddof=1) / math.sqrt(len(d))
    return [float(d.mean() - h), float(d.mean() + h)]


def verdict(res: list[dict], tag: str = "on") -> dict:
    g = {(r["arm"], r["seed"]): r["summary"][tag] for r in res}
    L = [g[("exd_intero", s)] for s in SEEDS]
    F = [g[("exd_frozen", s)] for s in SEEDS]
    col = lambda xs, k: np.array([x[k] for x in xs], float)
    fl, ff, rnd = col(L, "faints_1k"), col(F, "faints_1k"), col(F, "random_faints_1k")
    food_l, food_f = col(L, "food_1k"), col(F, "food_1k")
    a_wins, a_diff = int((ff < rnd).sum()), float((ff - rnd).mean())
    floor = float(ff.mean()) < 0.5
    if floor:
        d_b = food_f - food_l                                  # negative = learn eats more
    else:
        d_b = fl - ff
    b_wins, b_diff, b_ci = int((d_b < 0).sum()), float(d_b.mean()), _ci(d_b)
    c_wins = int((food_l > food_f).sum())
    return dict(
        a=dict(wins=a_wins, mean_diff=a_diff, ci=_ci(ff - rnd), passes=a_wins >= 8 and a_diff < 0),
        b=dict(on="food" if floor else "faints", wins=b_wins, mean_diff=b_diff, ci=b_ci, d=d_b.tolist(),
               passes=b_wins >= 7 and b_diff < 0, secondary_rung1=b_wins >= 8 and b_ci[1] < 0),
        c=dict(wins=c_wins, mean_diff=float((food_l - food_f).mean()), passes=c_wins >= 7),
        per_seed=[dict(seed=s, learn=fl[i], frozen=ff[i], random=rnd[i], food_learn=food_l[i], food_frozen=food_f[i],
                       bumps_learn=L[i]["bumps_1k"], bumps_frozen=F[i]["bumps_1k"], dom_learn=L[i]["dominance"],
                       dom_frozen=F[i]["dominance"], prior_w_ratio_learn=L[i]["prior_w_ratio"],
                       faints_q_learn=L[i]["faints_q"], faints_q_frozen=F[i]["faints_q"],
                       E_q4_learn=L[i]["E_q"][-1], N_q4_learn=L[i]["N_q"][-1])
                  for i, s in enumerate(SEEDS)],
        dominance_frozen=float(col(F, "dominance").mean()), means=dict(
            learn=float(fl.mean()), frozen=float(ff.mean()), random=float(rnd.mean()),
            food_learn=float(food_l.mean()), food_frozen=float(food_f.mean())))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--analyse", default="")
    a = ap.parse_args()
    if a.analyse:
        res = json.loads((Path(a.analyse) / "results.json").read_text())
    else:
        root = RESULTS / "innate_step3"
        if root.exists() and any(root.iterdir()):
            raise SystemExit(f"{root} already has a run: step 3 runs exactly once")
        jobs = [(COND, arm, s, STEPS) for arm in ms.ARMS for s in SEEDS]
        jobs.sort(key=lambda j: j[1] != "exd_intero")
        run = new_run("innate_step3", {"cond": COND, "seeds": SEEDS, "steps": STEPS}, "eval")
        res = []
        with mp.Pool(WORKERS) as pool:
            for r in pool.imap_unordered(ms.life, jobs):
                r["summary"] = m = ms.summary(r)
                res.append(r)
                on = m["on"]
                print(f"{r['arm']:10s} seed {r['seed']}  faints/1k {on['faints_1k']:.2f} (random "
                      f"{on['random_faints_1k']:.2f})  food/1k {on['food_1k']:.2f}  dom {on['dominance']:.2f}  "
                      f"prior_w {on['prior_w_ratio']:.2f}  ({r['wall_s']:.0f}s)", flush=True)
                write_json(run / "results.json", sorted(res, key=lambda x: (x["arm"], x["seed"])))
        print(run)
    v = {"on": verdict(res, "on"), "off": verdict(res, "off")}
    if not a.analyse:
        write_json(run / "verdict.json", v)
    print(json.dumps({t: {k: v[t][k] for k in ("a", "b", "c", "means", "dominance_frozen")} for t in v}, indent=1))


if __name__ == "__main__":
    main()
