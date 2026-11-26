"""Fix bench for the crowded-input break of the bridge bench (F3).

Protocol and criteria: research/PROTOCOL_FIX_F3.md (committed before this file, c0a8048).
The brain is abi/bridge.py's Brain (d4c49c4) with ONE mechanism added; with mech=None it makes exactly the same
choices (tests/test_fix_f3.py). Task, noise channels, schedule, reward and seeds are the bridge bench's own.

  B  efference-copy gate: after the choice window, eligibility onto every non-chosen pool is set to 0
  A  heterosynaptic normalisation: after every trial, each motor neuron's plastic input weights are shifted by
     one common amount so their sum returns to its value at birth, then clipped to [0, w_max]
  C  divisive input normalisation: current into a lit channel = gain x (1 + s) / (s + lit channels), s = 1

    python -m abi.fix_f3 --seeds 100 101                        # code check (tuning seeds, logged, not deciding)
    python -m abi.fix_f3 --seeds 0 1 2 3 4 5 6 7 8 9 --eval     # the one measurement
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time

import numpy as np

from abi import bridge
from abi.operant import Config
from common.runlog import new_run, write_json
from common.seeding import stream

MECHS = ("B", "A", "C")
C_SIGMA = 1.0                                   # mechanism C, fixed by the protocol
# (mechanism, bridge condition, arm) in the registered order: every n = 8 life first, then n = 0
CONDITIONS = ([(m, "F3_n8", "external") for m in MECHS] + [("C", "F3_n8", "off")]
              + [(m, "F3_n0", "external") for m in MECHS])


class Brain(bridge.Brain):
    def __init__(self, cfg: Config, seed: int, arm: str, n_extra: int = 0, m: int = 2, mech: str | None = None):
        super().__init__(cfg, seed, arm, n_extra=n_extra, m=m)
        assert mech in (None, *MECHS)
        self.mech = mech
        net = self.net
        self._k = np.flatnonzero(net.plastic)                     # plastic synapses: input channel -> motor
        self._post = net.syn_post[self._k] - self.nc              # motor neuron index 0..nm-1
        self._post_pool = self.pool[self._post]
        self._n_in = np.bincount(self._post, minlength=self.nm).astype(float)
        self._s0 = np.bincount(self._post, weights=net.w[self._k], minlength=self.nm)

    def choose(self, cue: int, extra_on: np.ndarray | None = None) -> int:
        """bridge.Brain.choose with the same random draws in the same order; C scales the input current."""
        c, net, nc, nm, m = self.cfg, self.net, self.nc, self.nm, self.m
        net.I_ext[:] = 0.0
        on = self.cue_of == cue
        lit = 1
        if extra_on is not None:
            on = on | np.concatenate([np.zeros(2, bool), extra_on])[self.cue_of]
            lit += int(extra_on.sum())
        scale = (1.0 + C_SIGMA) / (C_SIGMA + lit) if self.mech == "C" else 1.0
        net.I_ext[:nc] = self.gain * on * scale
        net.I_ext[nc:nc + nm] = (c.motor_bias + c.motor_sigma * self._rng.standard_normal(nm)
                                 + c.motor_sigma_pool * self._rng.standard_normal(m)[self.pool])
        _, ids = net.run(c.cue_ms, record_cap=self._cap)
        sp = ids[(ids >= nc) & (ids < nc + nm)] - nc
        n = np.bincount(self.pool[sp], minlength=m)
        best = np.flatnonzero(n == n.max())
        a = int(best[self._rng.integers(len(best))]) if len(best) > 1 else int(best[0])
        if self.mech == "B":
            net.elig[self._k[self._post_pool != a]] = 0.0
        return a

    def outcome(self, fed: bool) -> float:
        da = super().outcome(fed)
        if self.mech == "A":
            self._normalise()
        return da

    def _normalise(self) -> None:
        """Mechanism A. When growth is fast the common shift pushes small weights below 0 and the clip keeps
        them at 0, so the sum is then NOT fully restored - that is the registered rule, not a bug."""
        net = self.net
        s = np.bincount(self._post, weights=net.w[self._k], minlength=self.nm)
        shift = (self._s0 - s) / self._n_in
        net.w[self._k] = np.clip(net.w[self._k] + shift[self._post], 0.0, self.cfg.w_max)


def life(job) -> dict:
    """bridge.life with the fix brain; same streams in the same order."""
    seed, mech, cond, arm = job
    f = bridge.CONDITIONS[cond]
    n = f.get("n", 0)
    t0 = time.perf_counter()
    brain = Brain(Config(), seed, arm, n_extra=bridge.N_BUILT, m=2, mech=mech)
    sched = stream(seed, "bridge.schedule")
    luck = stream(seed, "bridge.reward")
    noise = stream(seed, "bridge.noise")
    active = np.zeros(bridge.N_BUILT, bool)
    if n:
        active[stream(seed, "bridge.noise_channels").choice(bridge.N_BUILT, n, replace=False)] = True
    out = {"seed": seed, "mech": mech, "cond": cond, "arm": arm,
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
    for mech, cond, arm in CONDITIONS:
        rs = sorted((r for r in res if (r["mech"], r["cond"], r["arm"]) == (mech, cond, arm)), key=lambda r: r["seed"])
        if not rs:
            continue
        e = {}
        for ph, *_ in bridge.PHASES:
            c = [r["phases"][ph]["correct"] for r in rs]
            e[ph] = {"mean": float(np.mean(c)), "per_seed": c, "at_criterion": int(sum(x >= bridge.PASS for x in c))}
        s[f"{mech}/{cond}/{arm}"] = {"n": len(rs), **e}
    return s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--only", nargs="*", default=[], help="subset of conditions, e.g. B/F3_n8/external")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--eval", action="store_true", help="allow evaluation seeds 0-9 (the one logged run)")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    if any(0 <= s <= 9 for s in a.seeds) and not a.eval:
        raise SystemExit("evaluation seeds 0-9 need --eval (protocol: check code on seeds 100-101)")
    if a.workers > 2:
        raise SystemExit("at most 2 worker processes (repository rule 6)")
    conds = [c for c in CONDITIONS if not a.only or "/".join(c) in a.only]
    jobs = [(s, *c) for c in conds for s in a.seeds]
    run = new_run("abi_fix_f3", vars(a), a.tag)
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
