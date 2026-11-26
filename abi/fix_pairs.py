"""Fix bench F3, pair B+A.

Protocol and criteria: research/PROTOCOL_FIX_F3_PAIRS.md (committed before this file, 0822aa2).
The brain is abi/fix_f3.py's Brain (51953dd) with mechanisms B and A switched on together, each exactly as
registered there; with one mechanism it is identical to fix_f3 (tests/test_fix_pairs.py).

    python -m abi.fix_pairs --seeds 100 101 --only BA/F3_n8/external   # code check (logged, not deciding)
    python -m abi.fix_pairs --seeds 0 1 2 3 4 5 6 7 8 9 --eval         # the one measurement
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time

import numpy as np

from abi import bridge, fix_f3
from abi.operant import Config
from common.runlog import new_run, write_json
from common.seeding import stream

PAIRS = {"BA": ("B", "A")}
CONDITIONS = [("BA", "F3_n8", "external"), ("BA", "F3_n0", "external")]   # registered order
# the protocol's "FIXES -> next": n = 32 and n = 128, same seeds and rule; run only with --next
NEXT = [("BA", "F3_n32", "external"), ("BA", "F3_n128", "external")]


class Brain(fix_f3.Brain):
    def __init__(self, cfg: Config, seed: int, arm: str, n_extra: int = 0, m: int = 2, mechs=("B", "A")):
        super().__init__(cfg, seed, arm, n_extra=n_extra, m=m, mech=None)
        assert set(mechs) <= {"B", "A"}
        self.mechs = frozenset(mechs)

    def choose(self, cue: int, extra_on: np.ndarray | None = None) -> int:
        a = super().choose(cue, extra_on)                         # mech=None: the bridge choice, no gate
        if "B" in self.mechs:                                     # B at the same point as in fix_f3
            self.net.elig[self._k[self._post_pool != a]] = 0.0
        return a

    def outcome(self, fed: bool) -> float:
        da = super().outcome(fed)
        if "A" in self.mechs:
            self._normalise()
        return da


def life(job) -> dict:
    """fix_f3.life with the pair brain; same streams in the same order."""
    seed, pair, cond, arm = job
    n = bridge.CONDITIONS[cond].get("n", 0)
    t0 = time.perf_counter()
    brain = Brain(Config(), seed, arm, n_extra=bridge.N_BUILT, m=2, mechs=PAIRS[pair])
    sched = stream(seed, "bridge.schedule")
    luck = stream(seed, "bridge.reward")
    noise = stream(seed, "bridge.noise")
    active = np.zeros(bridge.N_BUILT, bool)
    if n:
        active[stream(seed, "bridge.noise_channels").choice(bridge.N_BUILT, n, replace=False)] = True
    out = {"seed": seed, "mech": pair, "cond": cond, "arm": arm,
           "noise_channels": np.flatnonzero(active).tolist(), "phases": {}}
    rule = bridge.RewardRule(luck)
    for name, trials, target in bridge.PHASES:
        correct = np.zeros(trials, bool)
        given = 0
        for t in range(trials):
            cue = int(sched.integers(2))
            extra = (noise.random(bridge.N_BUILT) < 0.5) & active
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
    for key in CONDITIONS + NEXT:
        rs = sorted((r for r in res if (r["mech"], r["cond"], r["arm"]) == key), key=lambda r: r["seed"])
        if not rs:
            continue
        e = {}
        for ph, *_ in bridge.PHASES:
            c = [r["phases"][ph]["correct"] for r in rs]
            e[ph] = {"mean": float(np.mean(c)), "per_seed": c, "at_criterion": int(sum(x >= bridge.PASS for x in c))}
        s["/".join(key)] = {"n": len(rs), **e}
    return s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--only", nargs="*", default=[], help="subset of conditions, e.g. BA/F3_n8/external")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--eval", action="store_true", help="allow evaluation seeds 0-9 (the one logged run)")
    ap.add_argument("--tag", default="")
    ap.add_argument("--next", action="store_true", help="run n = 32, 128 (only after B+A FIXES n = 8)")
    a = ap.parse_args()
    if any(0 <= s <= 9 for s in a.seeds) and not a.eval:
        raise SystemExit("evaluation seeds 0-9 need --eval (protocol: check code on seeds 100-101)")
    if a.workers > 2:
        raise SystemExit("at most 2 worker processes (repository rule 6)")
    conds = [c for c in (NEXT if a.next else CONDITIONS) if not a.only or "/".join(c) in a.only]
    jobs = [(s, *c) for c in conds for s in a.seeds]
    run = new_run("abi_fix_pairs", vars(a), a.tag)
    res = []
    with mp.Pool(min(a.workers, len(jobs))) as pool:
        for r in pool.imap(life, jobs):
            res.append(r)
            L, R = r["phases"]["learn"], r["phases"]["reversal"]
            w = L["weights"]["cue"]
            print(f"{r['mech']} {r['cond']:7s} {r['arm']:8s} seed {r['seed']:3d}  learn {L['correct']:.2f} "
                  f"reversal {R['correct']:.2f}  w[A] {w[0][0]:.2f},{w[0][1]:.2f} w[B] {w[1][0]:.2f},{w[1][1]:.2f}"
                  f"  ({r['wall_s']:.0f}s)", flush=True)
            write_json(run / "results.json", res)              # partial results survive an interruption
    summ = summarise(res)
    write_json(run / "summary.json", summ)
    print()
    for key, e in summ.items():
        print(f"== {key:22s} learn {e['learn']['mean']:.2f} at criterion {e['learn']['at_criterion']}/{e['n']}   "
              f"reversal {e['reversal']['mean']:.2f} {e['reversal']['at_criterion']}/{e['n']}")
    print(run)


if __name__ == "__main__":
    main()
