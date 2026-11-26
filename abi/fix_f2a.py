"""Fix bench for the bridge F2a break: mechanism T, eligibility trace tau_c = 1000 ms.

Protocol and criteria: research/PROTOCOL_FIX_F2A.md (committed before this file, 6a43a52).
The brain, task, reward rule and random streams are abi/bridge.py (d4c49c4) unchanged; the only difference is
the one constant tau_c. With tau_c = 200 ms this life is identical to bridge.life (tests/test_fix_f2a.py).

    python -m abi.fix_f2a --seeds 100 101 --conds T/base T/F2a_j2 --arms external --workers 1   # code check
    python -m abi.fix_f2a --seeds 0 1 2 3 4 5 6 7 8 9 --eval --workers 1                        # the one run
"""
from __future__ import annotations

import argparse
import dataclasses
import multiprocessing as mp
import time

import numpy as np

from abi import bridge
from abi.operant import Config
from common.runlog import new_run, write_json
from common.seeding import stream

TAU_C = 1000.0                      # Izhikevich (2007); default of abi/net.py Plasticity. Fixed, never tuned.
# registered conditions, in measurement order: (condition, arm); the F3 side report first (slow)
CONDITIONS = [("T/F3_n8", "external"),
              ("T/base", "external"), ("T/F2a_j1", "external"), ("T/F2a_j2", "external"), ("T/F2a_j5", "external"),
              ("T/base", "on"), ("T/F2a_j1", "on"), ("T/F2a_j2", "on"), ("T/F2a_j5", "on")]
DECIDING = ("T/base", "T/F2a_j1", "T/F2a_j2")


def config(tau_c: float = TAU_C) -> Config:
    return dataclasses.replace(Config(), tau_c=tau_c)


def life(job) -> dict:
    """bridge.life with Config(tau_c); same streams in the same order."""
    seed, arm, cond, *rest = job
    tau_c = rest[0] if rest else TAU_C
    f = bridge.CONDITIONS[cond.split("/", 1)[1]]
    p, j, k, n, m = f.get("p", 1.0), f.get("j", 0), f.get("k", 1), f.get("n", 0), f.get("m", 2)
    f3 = bool(f.get("f3"))
    t0 = time.perf_counter()
    brain = bridge.Brain(config(tau_c), seed, arm, n_extra=bridge.N_BUILT if f3 else 0, m=m)
    sched = stream(seed, "bridge.schedule")
    luck = stream(seed, "bridge.reward")
    noise = stream(seed, "bridge.noise")
    active = np.zeros(bridge.N_BUILT, bool)
    if n:
        active[stream(seed, "bridge.noise_channels").choice(bridge.N_BUILT, n, replace=False)] = True
    out = {"seed": seed, "arm": arm, "cond": cond, "tau_c": tau_c,
           "noise_channels": np.flatnonzero(active).tolist(), "phases": {}}
    rule = bridge.RewardRule(luck, p, j, k)
    for name, trials, target in bridge.PHASES:
        correct = np.zeros(trials, bool)
        given = 0
        for t in range(trials):
            cue = int(sched.integers(2))
            extra = (noise.random(bridge.N_BUILT) < 0.5) & active if f3 else None
            a = brain.choose(cue, extra)
            ok = a == target[cue]
            fed = rule.step(ok)
            brain.outcome(fed)
            correct[t] = ok
            given += fed
        out["phases"][name] = {**bridge._phase_record(correct, given), "weights": brain.weights()}
    out["energy"] = brain.net.energy()
    out["wall_s"] = time.perf_counter() - t0
    return out


def summarise(res: list) -> dict:
    s = {}
    for cond, arm in CONDITIONS:
        rs = sorted((r for r in res if r["cond"] == cond and r["arm"] == arm), key=lambda r: r["seed"])
        if not rs:
            continue
        e = {}
        for ph, *_ in bridge.PHASES:
            q = [r["phases"][ph] for r in rs]
            c = [x["correct"] for x in q]
            e[ph] = {"mean": float(np.mean(c)), "median": float(np.median(c)), "per_seed": c,
                     "at_criterion": int(sum(x >= bridge.PASS for x in c)),
                     "rewards_mean": float(np.mean([x["rewards"] for x in q])),
                     "holds_at_end": int(sum(x["holds_at_end"] for x in q)),
                     "trials_to_criterion": [x["trials_to_criterion"] for x in q]}
        s[f"{cond}/{arm}"] = {"n": len(rs), **e}
    return s


def main() -> None:
    conds = sorted({c for c, _ in CONDITIONS})
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--conds", nargs="+", default=None, choices=conds)
    ap.add_argument("--arms", nargs="+", default=None, choices=("external", "on"))
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--eval", action="store_true", help="allow evaluation seeds 0-9 (the one logged run)")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    if any(0 <= s <= 9 for s in a.seeds) and not a.eval:
        raise SystemExit("evaluation seeds 0-9 need --eval (protocol: code check on seeds 100-101)")
    if a.workers > 2:
        raise SystemExit("at most 2 worker processes (repository rule 6)")
    todo = [(c, arm) for c, arm in CONDITIONS
            if (a.conds is None or c in a.conds) and (a.arms is None or arm in a.arms)]
    jobs = [(s, arm, c) for c, arm in todo for s in a.seeds]
    run = new_run("abi_fix_f2a", vars(a), a.tag)
    with mp.Pool(min(a.workers, len(jobs))) as pool:
        res = []
        for r in pool.imap(life, jobs):
            res.append(r)
            L = r["phases"]["learn"]
            print(f"{r['cond']:10s} {r['arm']:8s} seed {r['seed']:3d}  learn {L['correct']:.2f} "
                  f"reversal {r['phases']['reversal']['correct']:.2f}  correct {L['n_correct']} rewards {L['rewards']}"
                  f"  w {r['phases']['learn']['weights']['cue']}  ({r['wall_s']:.0f}s)", flush=True)
    summ = summarise(res)
    write_json(run / "results.json", res)
    write_json(run / "summary.json", summ)
    print()
    for key, e in summ.items():
        print(f"== {key:20s} learn mean {e['learn']['mean']:.2f} median {e['learn']['median']:.2f} "
              f"at criterion {e['learn']['at_criterion']}/{e['n']}   "
              f"reversal {e['reversal']['at_criterion']}/{e['n']}   rewards in learn {e['learn']['rewards_mean']:.0f}")
    print(run)


if __name__ == "__main__":
    main()
