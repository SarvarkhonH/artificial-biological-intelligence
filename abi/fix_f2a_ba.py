"""The B+A brain on delayed reward (bridge F2a).

Protocol and criteria: research/PROTOCOL_FIX_F2A_BA.md (670622e) with amendment A1 (9c3a021).
Brain: abi/fix_pairs.py Brain with mechs=("B", "A"), imported unchanged (cd0a1a6). Registered conditions (A1) use
the 128-silent-channel brain (`BA/n0_j*`); the original `BA/<bridge cond>` lives (no extra channels) stay callable
for the tests and the logged code check.
Task, reward rule and streams: abi/bridge.py (d4c49c4). With mechs=() the life is bridge.life (tests).

    python -m abi.fix_f2a_ba --seeds 100 101 --conds BA/n0_j2 --workers 1 --tag check   # code check (A1)
    python -m abi.fix_f2a_ba --seeds 0 1 2 3 4 5 6 7 8 9 --eval                       # the one run
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time

import numpy as np

from abi import bridge, fix_pairs
from abi.operant import Config
from common.runlog import new_run, write_json
from common.seeding import stream

SILENT = {f"n0_j{j}": {"j": j, "silent": True} for j in (0, 1, 2, 5)}      # A1: 128 built channels, all silent
CONDITIONS = [("BA/n0_j0", "external"), ("BA/n0_j1", "external"), ("BA/n0_j2", "external"),
              ("BA/n0_j5", "external")]
DECIDING = ("BA/n0_j0", "BA/n0_j1", "BA/n0_j2")


def _factor(cond: str) -> dict:
    name = cond.split("/", 1)[1]
    return SILENT[name] if name in SILENT else bridge.CONDITIONS[name]


def life(job) -> dict:
    """bridge.life with the B+A brain (or mechs given as a 4th element); same streams in the same order."""
    seed, arm, cond, *rest = job
    mechs = tuple(rest[0]) if rest else ("B", "A")
    f = _factor(cond)
    assert not f.get("f3") and f.get("m", 2) == 2
    p, j, k = f.get("p", 1.0), f.get("j", 0), f.get("k", 1)
    silent = bool(f.get("silent"))
    t0 = time.perf_counter()
    brain = fix_pairs.Brain(Config(), seed, arm, n_extra=bridge.N_BUILT if silent else 0, m=2, mechs=mechs)
    sched = stream(seed, "bridge.schedule")
    luck = stream(seed, "bridge.reward")
    noise = stream(seed, "bridge.noise")               # drawn as in bridge/fix_pairs F3 lives; all channels silent
    out = {"seed": seed, "arm": arm, "cond": cond, "mechs": list(mechs), "noise_channels": [], "phases": {}}
    rule = bridge.RewardRule(luck, p, j, k)
    for name, trials, target in bridge.PHASES:
        correct = np.zeros(trials, bool)
        given = 0
        for t in range(trials):
            cue = int(sched.integers(2))
            extra = None
            if silent:                                  # same draw as an F3 life; no channel is active
                extra = (noise.random(bridge.N_BUILT) < 0.5) & np.zeros(bridge.N_BUILT, bool)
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
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--conds", nargs="+", default=None, choices=sorted({c for c, _ in CONDITIONS}))
    ap.add_argument("--arms", nargs="+", default=None, choices=("external",))
    ap.add_argument("--workers", type=int, default=2)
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
    run = new_run("abi_fix_f2a_ba", vars(a), a.tag)
    with mp.Pool(min(a.workers, len(jobs))) as pool:
        res = []
        for r in pool.imap(life, jobs):
            res.append(r)
            L = r["phases"]["learn"]
            w = [[round(x, 2) for x in row] for row in L["weights"]["cue"]]
            print(f"{r['cond']:10s} {r['arm']:8s} seed {r['seed']:3d}  learn {L['correct']:.2f} "
                  f"reversal {r['phases']['reversal']['correct']:.2f}  correct {L['n_correct']} rewards {L['rewards']}"
                  f"  w {w}  ({r['wall_s']:.0f}s)", flush=True)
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
