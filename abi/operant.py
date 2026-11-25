"""Biological validation #5 - instrumental (operant) conditioning with reversal.

Protocol and success criteria: research/PROTOCOL_OPERANT.md (committed before this file existed).
The result to reproduce (Thorndike 1898, law of effect; reversal learning): an action that is followed by food
in the presence of a cue is chosen more often in that cue; when the rule is reversed, the choice follows.

Circuit (Izhikevich neurons, local learning only; see abi/net.py):
    cue A (n_cue RS) --plastic--> LEFT pool, RIGHT pool (n_motor RS each)
    cue B (n_cue RS) --plastic--> LEFT pool, RIGHT pool
    optional lateral inhibition between the pools (world deviation D1): pool -> own FS cells -> other pool
  Motor noise: one random current per pool and a small one per neuron, redrawn every trial.
  The action of a trial is the pool with more spikes while the cue is on; ties are broken at random.
  Food comes right after a correct choice. Dopamine arrives at the start of the pause that follows:
    arm "on":       a body with energy; burst = da_food x energy gain x hunger (1 - energy before the food)
    arm "external": a fixed pulse da_fixed for every reward, no body
  Third factor = that signal minus its slow running average over trials when baseline_tau > 0
  (reward-modulated STDP needs this baseline: Fremaux, Sprekeler & Gerstner 2010); the raw signal when 0.
  arm "off": same circuit and noise, plasticity off.   arm "random": a coin, no brain.

Nothing here names a cue-action pair: initial cue -> motor weights are i.i.d. from one distribution, the two
pools and the two cues are wired identically (tests/test_operant.py). The brain is never told the phase.

    python -m abi.operant --seeds 100 101 102                         # tuning seeds
    python -m abi.operant --seeds 0 1 2 3 4 5 6 7 8 9 --eval          # the logged evaluation run
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time
from dataclasses import dataclass

import numpy as np

from common.runlog import new_run, write_json
from common.seeding import stream

ARMS = ("on", "off", "random", "external")
LEFT, RIGHT = 0, 1
A, B = 0, 1
# (name, trials, cues shown, rewarded action for cue A, for cue B) - fixed by the protocol, never tuned
PHASES = (("acq_A", 300, (A,), LEFT, RIGHT),
          ("acq_B", 300, (B,), LEFT, RIGHT),
          ("both", 200, (A, B), LEFT, RIGHT),
          ("reversal", 600, (A, B), RIGHT, LEFT))
LAST = 50                    # `correct` = fraction of rewarded choices in the last LAST trials of a phase
PASS = 0.80


@dataclass
class Config:
    # Frozen 2026-11-25 on tuning seeds 100-109 (research/RESULTS_OPERANT.md), before any run on seeds 0-9.
    n_cue: int = 40
    n_motor: int = 20
    cue_ms: int = 50             # cue on; the choice is read in this window
    iti_ms: int = 300            # pause; dopamine arrives at its first ms
    cue_I: float = 20.0          # current into a cue neuron while its cue is on (x 0.8..1.2 per cell)
    motor_bias: float = 1.5
    motor_sigma: float = 0.5     # per-neuron noise
    motor_sigma_pool: float = 5.0   # noise shared by a pool
    w_init: float = 0.1          # initial weights ~ U(0, w_init), one draw for all synapses
    w_max: float = 4.0
    a_plus: float = 0.1
    a_minus: float = 0.0         # eligibility = pre-before-post only (with 0.15 the bench ANTI-learns, see results)
    tau_c: float = 200.0
    tau_d: float = 200.0
    da_tonic: float = 0.0
    da_fixed: float = 0.1        # arm "external"
    da_food: float = 4.0         # arm "on": burst = da_food x gain x hunger
    baseline_tau: float = 20.0   # trials; 0 = no baseline
    food: float = 0.03           # body: energy per food
    cost: float = 0.03           # body: energy per trial (food-restricted: stays hungry unless perfect)
    n_inh: int = 5
    w_mi: float = 8.0
    w_inh: float = 3.0


class Brain:
    def __init__(self, cfg: Config, seed: int, arm: str):
        from abi.net import MODE_DA, MODE_NONE, Network, Plasticity
        self.cfg, self.arm = c, arm = cfg, arm
        nc, nm = 2 * c.n_cue, 2 * c.n_motor
        ni = 2 * c.n_inh if c.w_inh > 0 else 0
        self.nc, self.nm = nc, nm
        self.cue_of = np.repeat(np.arange(2), c.n_cue)
        self.pool = np.repeat(np.arange(2), c.n_motor)
        self.net = net = Network(["RS"] * (nc + nm) + ["FS"] * ni, seed=seed, plasticity=Plasticity(
            mode=MODE_NONE if arm == "off" else MODE_DA, a_plus=c.a_plus, a_minus=c.a_minus, tau_c=c.tau_c,
            tau_d=c.tau_d, da_tonic=c.da_tonic, w_max=c.w_max))
        rng = stream(seed, "operant.wiring")
        pre = [np.repeat(np.arange(nc), nm)]
        post = [np.tile(nc + np.arange(nm), nc)]
        w = [rng.uniform(0.0, c.w_init, nc * nm)]                 # ONE distribution, one call
        for p in range(2 if ni else 0):
            mot = nc + np.flatnonzero(self.pool == p)
            other = nc + np.flatnonzero(self.pool != p)
            inh = nc + nm + p * c.n_inh + np.arange(c.n_inh)
            pre += [np.repeat(mot, len(inh)), np.repeat(inh, len(other))]
            post += [np.tile(inh, len(mot)), np.tile(other, len(inh))]
            w += [np.full(len(mot) * len(inh), c.w_mi), np.full(len(inh) * len(other), -c.w_inh)]
        net.set_synapses(np.concatenate(pre), np.concatenate(post), np.concatenate(w))
        net.plastic = np.ascontiguousarray(net.syn_pre < nc)       # only cue -> motor synapses learn
        self.gain = stream(seed, "operant.cells").uniform(0.8, 1.2, nc) * c.cue_I
        self._rng = stream(seed, "operant.noise")
        self.energy = 0.5
        self.baseline = 0.0

    def choose(self, cue: int) -> int:
        c, net, nc, nm = self.cfg, self.net, self.nc, self.nm
        net.I_ext[:] = 0.0
        net.I_ext[:nc] = self.gain * (self.cue_of == cue)
        net.I_ext[nc:nc + nm] = (c.motor_bias + c.motor_sigma * self._rng.standard_normal(nm)
                                 + c.motor_sigma_pool * self._rng.standard_normal(2)[self.pool])
        _, ids = net.run(c.cue_ms, record_cap=4000)
        m = ids[(ids >= nc) & (ids < nc + nm)] - nc
        n = np.bincount(self.pool[m], minlength=2)
        return int(self._rng.integers(2)) if n[0] == n[1] else int(np.argmax(n))

    def outcome(self, fed: bool) -> float:
        """The pause after the choice. Returns the dopamine that was released."""
        c, net = self.cfg, self.net
        if self.arm == "on":                                   # interoception: the body feels the food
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

    def weights(self) -> list:
        """Mean weight for [cue][action]."""
        net = self.net
        k = np.flatnonzero(net.plastic)
        cu, ac = self.cue_of[net.syn_pre[k]], self.pool[net.syn_post[k] - self.nc]
        return [[float(net.w[k][(cu == i) & (ac == j)].mean()) for j in range(2)] for i in range(2)]


def life(job) -> dict:
    seed, arm, overrides = job
    cfg = Config(**(overrides or {}))
    t0 = time.perf_counter()
    brain = None if arm == "random" else Brain(cfg, seed, arm)
    coin = stream(seed, "operant.coin")
    sched = stream(seed, "operant.schedule")          # the same cue sequence for every arm of a seed
    out = {"seed": seed, "arm": arm, "phases": {}}
    for name, n, cues, rew_a, rew_b in PHASES:
        hits = np.zeros(n, bool)
        choice = np.zeros(n, np.int8)
        shown = np.zeros(n, np.int8)
        for t in range(n):
            cue = cues[int(sched.integers(len(cues)))]
            a = int(coin.integers(2)) if brain is None else brain.choose(cue)
            fed = a == (rew_a if cue == A else rew_b)
            if brain is not None:
                brain.outcome(fed)
            hits[t], choice[t], shown[t] = fed, a, cue
        out["phases"][name] = {
            "correct": float(hits[-LAST:].mean()),
            "curve": [float(hits[i:i + LAST].mean()) for i in range(0, n, LAST)],
            "left_frac": float((choice == LEFT).mean()),
            "weights": brain.weights() if brain is not None else None,
            "energy_body": brain.energy if brain is not None else None}
    out["pass"] = bool(all(p["correct"] >= PASS for p in out["phases"].values()))
    out["energy"] = brain.net.energy() if brain is not None else None
    out["wall_s"] = time.perf_counter() - t0
    return out


def summarise(res: list) -> dict:
    s = {}
    for arm in ARMS:
        rs = sorted((r for r in res if r["arm"] == arm), key=lambda r: r["seed"])
        if not rs:
            continue
        s[arm] = {"seeds": [r["seed"] for r in rs], "passes": int(sum(r["pass"] for r in rs)), "n": len(rs),
                  "per_phase": {name: {"correct": [r["phases"][name]["correct"] for r in rs],
                                       "seeds_at_criterion": int(sum(r["phases"][name]["correct"] >= PASS for r in rs))}
                                for name, *_ in PHASES}}
    return s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--arms", nargs="+", default=list(ARMS), choices=ARMS)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--eval", action="store_true", help="allow evaluation seeds 0-9 (logged runs only)")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE", help="override Config (tuning seeds only)")
    ap.add_argument("--no-inhibition", action="store_true", help="control: remove the lateral inhibition")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    ints = ("n_cue", "n_motor", "cue_ms", "iti_ms", "n_inh")
    overrides = {k: (int(v) if k in ints else float(v)) for k, v in (kv.split("=") for kv in a.set)}
    on_eval = any(0 <= s <= 9 for s in a.seeds)
    if on_eval and not a.eval:
        raise SystemExit("evaluation seeds 0-9 need --eval (protocol: tune on seeds 100-109 only)")
    if on_eval and overrides:
        raise SystemExit("evaluation seeds run the committed Config only; --set is for tuning seeds")
    if a.no_inhibition:
        overrides = {**overrides, "w_inh": 0.0}
    if a.workers > 2:
        raise SystemExit("at most 2 worker processes (repository rule 6)")
    jobs = [(s, arm, overrides) for arm in a.arms for s in a.seeds]
    run = new_run("abi_operant", vars(a), a.tag)
    with mp.Pool(min(a.workers, len(jobs))) as pool:
        res = pool.map(life, jobs)
    summ = summarise(res)
    write_json(run / "results.json", res)
    write_json(run / "summary.json", summ)
    names = [p[0] for p in PHASES]
    for r in sorted(res, key=lambda r: (ARMS.index(r["arm"]), r["seed"])):
        row = "  ".join(f"{n} {r['phases'][n]['correct']:.2f}" for n in names)
        w = r["phases"]["reversal"]["weights"]
        ws = "" if w is None else f"  w[A][L,R] {w[0][0]:.2f},{w[0][1]:.2f} w[B][L,R] {w[1][0]:.2f},{w[1][1]:.2f}"
        print(f"{r['arm']:8s} seed {r['seed']:3d}  {row}  pass={r['pass']}{ws}  ({r['wall_s']:.0f}s)")
    for arm, e in summ.items():
        per = "  ".join(f"{n} {e['per_phase'][n]['seeds_at_criterion']}/{e['n']}" for n in names)
        print(f"== {arm:8s} seeds passing all four phases: {e['passes']}/{e['n']}   at criterion per phase: {per}")
    print(run)


if __name__ == "__main__":
    main()
