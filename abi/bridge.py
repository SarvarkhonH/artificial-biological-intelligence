"""Bridge bench: the operant task with ONE difference from the maze added at a time.

Protocol and criteria: research/PROTOCOL_BRIDGE.md with amendment A1 (both committed before this file).
The circuit and every constant are the frozen operant configuration (abi/operant.py, commit 17b847e); this file
only generalises the circuit to extra input channels and `m` motor pools. With no extra channels and m = 2 it
makes exactly the same choices as abi/operant.py's Brain (tests/test_bridge.py).

Factors (each varied alone, all others at level 0):
  F1  p     a correct choice is rewarded with probability p                          1, 0.5, 0.2, 0.05
  F2a j     the dopamine of a correct choice comes in the pause of the j-th next trial  0, 1, 2, 5
  F2b k     reward only after k correct choices in a row; a wrong one restarts         1, 2, 3, 5
  F3  n     128 extra channels always built; n of them (drawn per seed) are noise, each on with
            probability 0.5 per trial, independent of cue, choice and reward; the rest are silent  0, 8, 32, 128
  F4  m     motor pools; A -> 0, B -> 1 (swapped in reversal), pools 2.. never rewarded  2, 5

    python -m abi.bridge --seeds 100 101                      # debugging (tuning seeds)
    python -m abi.bridge --seeds 0 1 2 3 4 5 6 7 8 9 --eval   # the one logged measurement
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time

import numpy as np

from abi.operant import Config
from common.runlog import new_run, write_json
from common.seeding import stream

ARMS = ("external", "on", "off")
PHASES = (("learn", 1000, (0, 1)), ("reversal", 1000, (1, 0)))   # rewarded pool for cue A, cue B
LAST = 100                   # deciding `correct` = accuracy in the last 100 choices of a phase
FINAL = 50                   # also reported: final accuracy (last 50) and the curve in blocks of 50
PASS = 0.80
N_BUILT = 128                # F3: extra channels built at every F3 level (same neurons and synapses)
CONDITIONS = {"base": {}, "F1_p0.5": {"p": 0.5}, "F1_p0.2": {"p": 0.2}, "F1_p0.05": {"p": 0.05},
              "F2a_j1": {"j": 1}, "F2a_j2": {"j": 2}, "F2a_j5": {"j": 5},
              "F2b_k2": {"k": 2}, "F2b_k3": {"k": 3}, "F2b_k5": {"k": 5},
              "F3_n0": {"n": 0, "f3": True}, "F3_n8": {"n": 8, "f3": True}, "F3_n32": {"n": 32, "f3": True},
              "F3_n128": {"n": 128, "f3": True}, "F4_m5": {"m": 5}}


class Brain:
    """abi.operant.Brain with 2 + n_extra input channels and m motor pools. Same streams, same draw order."""

    def __init__(self, cfg: Config, seed: int, arm: str, n_extra: int = 0, m: int = 2):
        from abi.net import MODE_DA, MODE_NONE, Network, Plasticity
        self.cfg, self.arm, self.m, self.n_extra = c, arm, m, _ = cfg, arm, m, n_extra
        n_ch = 2 + n_extra
        nc, nm = n_ch * c.n_cue, m * c.n_motor
        ni = m * c.n_inh if c.w_inh > 0 else 0
        self.nc, self.nm = nc, nm
        self.cue_of = np.repeat(np.arange(n_ch), c.n_cue)
        self.pool = np.repeat(np.arange(m), c.n_motor)
        self.net = net = Network(["RS"] * (nc + nm) + ["FS"] * ni, seed=seed, plasticity=Plasticity(
            mode=MODE_NONE if arm == "off" else MODE_DA, a_plus=c.a_plus, a_minus=c.a_minus, tau_c=c.tau_c,
            tau_d=c.tau_d, da_tonic=c.da_tonic, w_max=c.w_max))
        rng = stream(seed, "operant.wiring")
        pre = [np.repeat(np.arange(nc), nm)]
        post = [np.tile(nc + np.arange(nm), nc)]
        w = [rng.uniform(0.0, c.w_init, nc * nm)]                 # ONE distribution, one call
        for p in range(m if ni else 0):
            mot = nc + np.flatnonzero(self.pool == p)
            other = nc + np.flatnonzero(self.pool != p)
            inh = nc + nm + p * c.n_inh + np.arange(c.n_inh)
            pre += [np.repeat(mot, len(inh)), np.repeat(inh, len(other))]
            post += [np.tile(inh, len(mot)), np.tile(other, len(inh))]
            w += [np.full(len(mot) * len(inh), c.w_mi), np.full(len(inh) * len(other), -c.w_inh)]
        net.set_synapses(np.concatenate(pre), np.concatenate(post), np.concatenate(w))
        net.plastic = np.ascontiguousarray(net.syn_pre < nc)
        self.gain = stream(seed, "operant.cells").uniform(0.8, 1.2, nc) * c.cue_I
        self._rng = stream(seed, "operant.noise")
        self._cap = max(4000, net.N * c.cue_ms)                   # never truncate the spikes that decide
        self.energy = 0.5
        self.baseline = 0.0

    def choose(self, cue: int, extra_on: np.ndarray | None = None) -> int:
        """extra_on: which extra channels carry input in this trial (default: none)."""
        c, net, nc, nm, m = self.cfg, self.net, self.nc, self.nm, self.m
        net.I_ext[:] = 0.0
        on = self.cue_of == cue
        if extra_on is not None:
            on = on | np.concatenate([np.zeros(2, bool), extra_on])[self.cue_of]
        net.I_ext[:nc] = self.gain * on
        net.I_ext[nc:nc + nm] = (c.motor_bias + c.motor_sigma * self._rng.standard_normal(nm)
                                 + c.motor_sigma_pool * self._rng.standard_normal(m)[self.pool])
        _, ids = net.run(c.cue_ms, record_cap=self._cap)
        sp = ids[(ids >= nc) & (ids < nc + nm)] - nc
        n = np.bincount(self.pool[sp], minlength=m)
        best = np.flatnonzero(n == n.max())
        return int(best[self._rng.integers(len(best))]) if len(best) > 1 else int(best[0])

    def outcome(self, fed: bool) -> float:
        c, net = self.cfg, self.net
        if self.arm == "on":
            before = max(self.energy - c.cost, 0.0)
            self.energy = min(before + c.food, 1.0) if fed else before
            signal = c.da_food * (self.energy - before) * (1.0 - before)
        else:
            signal = c.da_fixed if fed else 0.0
        da = signal
        if c.baseline_tau > 0:
            da = signal - self.baseline
            self.baseline += (signal - self.baseline) / c.baseline_tau
        net.I_ext[:] = 0.0
        pulse = np.zeros(c.iti_ms)
        pulse[0] = da
        net.run(c.iti_ms, da_pulse=pulse, record_cap=4000)
        return da

    def weights(self) -> dict:
        net = self.net
        k = np.flatnonzero(net.plastic)
        cu, ac = self.cue_of[net.syn_pre[k]], self.pool[net.syn_post[k] - self.nc]
        wk = net.w[k]
        out = {"cue": [[float(wk[(cu == i) & (ac == j)].mean()) for j in range(self.m)] for i in range(2)]}
        if (cu >= 2).any():
            out["extra"] = [float(wk[(cu >= 2) & (ac == j)].mean()) for j in range(self.m)]
        return out


class RewardRule:
    """F1, F2a, F2b in one place. step(correct) -> whether food is delivered in THIS trial's pause.
    Earned rewards wait in a first-in-first-out queue of fixed length j, so each one comes exactly j trials
    after the choice that earned it, whatever happens in between."""

    def __init__(self, luck, p: float = 1.0, j: int = 0, k: int = 1):
        self.luck, self.p, self.k = luck, p, k
        self.run = 0
        self.pending = [False] * j

    def step(self, correct: bool) -> bool:
        earned = False
        if correct:
            self.run += 1
            if self.run >= self.k:
                self.run = 0
                earned = bool(self.luck.random() < self.p)
        else:
            self.run = 0
        self.pending.append(earned)
        return self.pending.pop(0)


def _phase_record(correct: np.ndarray, rewards: int) -> dict:
    blocks = [float(correct[i:i + FINAL].mean()) for i in range(0, len(correct), FINAL)]
    hit = [b >= PASS for b in blocks]
    first = hit.index(True) if any(hit) else None
    return {"trials": int(len(correct)), "n_correct": int(correct.sum()), "rewards": int(rewards),
            "accuracy": float(correct.mean()), "correct": float(correct[-LAST:].mean()),
            "final": float(correct[-FINAL:].mean()), "curve": blocks,
            "trials_to_criterion": None if first is None else (first + 1) * FINAL,
            "holds_at_end": bool(hit[-1])}


def life(job) -> dict:
    seed, arm, cond = job
    f = CONDITIONS[cond]
    p, j, k, n, m = f.get("p", 1.0), f.get("j", 0), f.get("k", 1), f.get("n", 0), f.get("m", 2)
    f3 = bool(f.get("f3"))
    t0 = time.perf_counter()
    brain = Brain(Config(), seed, arm, n_extra=N_BUILT if f3 else 0, m=m)
    sched = stream(seed, "bridge.schedule")          # same cue sequence for every arm and condition of a seed
    luck = stream(seed, "bridge.reward")
    noise = stream(seed, "bridge.noise")
    active = np.zeros(N_BUILT, bool)
    if n:
        active[stream(seed, "bridge.noise_channels").choice(N_BUILT, n, replace=False)] = True
    out = {"seed": seed, "arm": arm, "cond": cond, "noise_channels": np.flatnonzero(active).tolist(), "phases": {}}
    rule = RewardRule(luck, p, j, k)
    for name, trials, target in PHASES:
        correct = np.zeros(trials, bool)
        given = 0
        for t in range(trials):
            cue = int(sched.integers(2))
            extra = (noise.random(N_BUILT) < 0.5) & active if f3 else None
            a = brain.choose(cue, extra)
            ok = a == target[cue]
            fed = rule.step(ok)
            brain.outcome(fed)
            correct[t] = ok
            given += fed
        out["phases"][name] = {**_phase_record(correct, given), "weights": brain.weights()}
    out["energy"] = brain.net.energy()
    out["wall_s"] = time.perf_counter() - t0
    return out


def summarise(res: list) -> dict:
    s = {}
    for cond in CONDITIONS:
        for arm in ARMS:
            rs = sorted((r for r in res if r["cond"] == cond and r["arm"] == arm), key=lambda r: r["seed"])
            if not rs:
                continue
            e = {}
            for ph, *_ in PHASES:
                q = [r["phases"][ph] for r in rs]
                c = [x["correct"] for x in q]
                e[ph] = {"mean": float(np.mean(c)), "per_seed": c, "at_criterion": int(sum(x >= PASS for x in c)),
                         "final_mean": float(np.mean([x["final"] for x in q])),
                         "rewards_mean": float(np.mean([x["rewards"] for x in q])),
                         "n_correct_mean": float(np.mean([x["n_correct"] for x in q])),
                         "holds_at_end": int(sum(x["holds_at_end"] for x in q)),
                         "trials_to_criterion": [x["trials_to_criterion"] for x in q],
                         "curve_mean": np.mean([x["curve"] for x in q], 0).round(3).tolist()}
            s[f"{cond}/{arm}"] = {"n": len(rs), **e}
    return s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--arms", nargs="+", default=list(ARMS), choices=ARMS)
    ap.add_argument("--conds", nargs="+", default=list(CONDITIONS), choices=list(CONDITIONS))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--eval", action="store_true", help="allow evaluation seeds 0-9 (the one logged run)")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    if any(0 <= s <= 9 for s in a.seeds) and not a.eval:
        raise SystemExit("evaluation seeds 0-9 need --eval (protocol: debug on seeds 100-109)")
    if a.workers > 2:
        raise SystemExit("at most 2 worker processes (repository rule 6)")
    jobs = [(s, arm, c) for c in a.conds for arm in a.arms for s in a.seeds]
    jobs.sort(key=lambda x: -int(bool(CONDITIONS[x[2]].get("f3"))))   # slow (F3) lives first
    run = new_run("abi_bridge", vars(a), a.tag)
    with mp.Pool(min(a.workers, len(jobs))) as pool:
        res = []
        for r in pool.imap_unordered(life, jobs):
            res.append(r)
            L = r["phases"]["learn"]
            print(f"{r['cond']:9s} {r['arm']:8s} seed {r['seed']:3d}  learn {L['correct']:.2f} "
                  f"reversal {r['phases']['reversal']['correct']:.2f}  correct {L['n_correct']} rewards {L['rewards']}"
                  f"  ({r['wall_s']:.0f}s)", flush=True)
    summ = summarise(res)
    write_json(run / "results.json", res)
    write_json(run / "summary.json", summ)
    print()
    for key, e in summ.items():
        print(f"== {key:20s} learn {e['learn']['mean']:.2f} at criterion {e['learn']['at_criterion']}/{e['n']}   "
              f"reversal {e['reversal']['mean']:.2f} {e['reversal']['at_criterion']}/{e['n']}   "
              f"rewards in learn {e['learn']['rewards_mean']:.0f}")
    print(run)


if __name__ == "__main__":
    main()
