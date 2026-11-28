"""Runner for research/PROTOCOL_BUMP_CONFIRM.md: C0 brain on evaluation seeds 0-9, both arms, ONCE.

Reuses benchmarks.maze_signal.life / summary unchanged. Refuses to run if an earlier results/bump_confirm run exists.

    python -m benchmarks.bump_confirm            # the single registered run (about 1.3 h, 2 workers)
    python -m benchmarks.bump_confirm --analyse results/bump_confirm/<run>   # recompute the verdict only
"""
from __future__ import annotations

import argparse
import math
import multiprocessing as mp
from pathlib import Path

import numpy as np

from benchmarks import maze_signal as ms
from common.runlog import RESULTS, new_run, write_json

SEEDS = list(range(10))
STEPS = 20_000
WORKERS = 2
T975_DF9 = 2.2622  # registered constant: two-sided 95% Student t, df = 9


def paired(res: list[dict], key: str, tag: str = "on") -> dict:
    g = {(r["arm"], r["seed"]): r["summary"][tag][key] for r in res}
    d = np.array([g[("exd_intero", s)] - g[("exd_frozen", s)] for s in SEEDS], dtype=float)
    m, sd = float(d.mean()), float(d.std(ddof=1))
    half = T975_DF9 * sd / math.sqrt(len(d))
    neg = int((d < 0).sum())
    n = len(d)  # exact two-sided sign test (descriptive), ties counted as non-negative
    k = min(neg, n - neg)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return dict(d=d.tolist(), mean=m, ci=[m - half, m + half], neg=neg, sign_p=p,
                learn=[g[("exd_intero", s)] for s in SEEDS], frozen=[g[("exd_frozen", s)] for s in SEEDS])


def verdict(res: list[dict]) -> dict:
    p, s = paired(res, "bumps_1k"), paired(res, "bumps_per_forward")
    prim, ci_ok, sec = p["neg"] >= 8, p["ci"][1] < 0, s["neg"] >= 8 and s["ci"][1] < 0
    if not prim:
        word = "not confirmed on independent seeds"
    elif not ci_ok:
        word = "direction repeats, size not established; not confirmed"
    elif sec:
        word = "confirmed: lowers bumps, partly by bumping less per forward move"
    else:
        word = "confirmed: lowers bumps, mainly by moving forward less"
    fwd = {arm: [r["on"]["report"]["actions"][0] / sum(r["on"]["report"]["actions"])
                 for r in sorted(res, key=lambda x: x["seed"]) if r["arm"] == arm] for arm in ms.ARMS}
    return dict(primary=p, secondary=s, off=paired(res, "bumps_1k", "off"), forward_share=fwd,
                primary_8of10=prim, ci_upper_below_0=ci_ok, secondary_passes=sec, wording=word)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--analyse", default="")
    a = ap.parse_args()
    if a.analyse:
        import json
        res = json.loads((Path(a.analyse) / "results.json").read_text())
    else:
        root = RESULTS / "bump_confirm"
        if root.exists() and any(root.iterdir()):
            raise SystemExit(f"{root} already has a run: PROTOCOL_BUMP_CONFIRM allows exactly one")
        jobs = [("C0", arm, s, STEPS) for arm in ms.ARMS for s in SEEDS]
        jobs.sort(key=lambda j: j[1] != "exd_intero")
        run = new_run("bump_confirm", {"seeds": SEEDS, "steps": STEPS, "workers": WORKERS}, "eval")
        res = []
        with mp.Pool(WORKERS) as pool:
            for r in pool.imap_unordered(ms.life, jobs):
                r["summary"] = m = ms.summary(r)
                res.append(r)
                print(f"{r['arm']:10s} seed {r['seed']}  bumps/1k on {m['on']['bumps_1k']:.1f}  "
                      f"per-forward {m['on']['bumps_per_forward']:.3f}  ({r['wall_s']:.0f}s)", flush=True)
                write_json(run / "results.json", sorted(res, key=lambda x: (x["arm"], x["seed"])))
        print(run)
    v = verdict(res)
    if not a.analyse:
        write_json(run / "verdict.json", v)
    import json
    print(json.dumps(v, indent=1))


if __name__ == "__main__":
    main()
