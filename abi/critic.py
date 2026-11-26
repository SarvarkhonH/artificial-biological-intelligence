"""A learned dopamine signal (critic) for the B+A brain on rare and delayed reward.

Protocol and criteria: research/PROTOCOL_CRITIC.md (committed before this file, 1af2843).

Actor: abi/fix_pairs.py Brain, mechs ("B", "A"), 128 built extra channels all silent (as BA/F3_n0, BA/n0_j*).
FastBrain is an exact equivalent of that brain: the silent channels never spike, so their 5 120 neurons only act
as mechanism A's weight reservoir; FastBrain simulates the 130 active neurons and keeps the silent weights as an
array under A, summed in the same order (tests/test_critic.py: identical choices and weights).

Critic (rate level, action-value): v[c, p] for input channel c and motor pool p.
    choice window ends:  e *= exp(-350 / tau_v);  e[cue, chosen] += 1        (efference copy as in mechanism B)
    pause:               V = w[cue, chosen]                                   (read before learning)
                         dopamine signal = da_fixed * (food + kappa * V), then the brain's own baseline
                         w += eta * (food - r_bar) * e,  w in [0, 1];  r_bar: running mean of food, 20 trials
Why not TD(0): the cues between a choice and its delayed food are random, no state links them, so bootstrapping
passes no credit; the critic needs its own long trace (tau_v = 2 s, Monte-Carlo-like). Why action-value: both
cues are rewarded equally often, only the (cue, action) pair predicts food. kappa = 0 is the B+A brain exactly.

    python -m abi.critic --seeds 100 101 --conds j2 p0.05 --arms CR --kappa 1 --eta 0.02 --tag tune
    python -m abi.critic --seeds 102 ... 109 --conds j0 j2 j5 p0.2 p0.05 --arms CR BA --kappa K --eta E
"""
from __future__ import annotations

import argparse
import math
import time

import numpy as np

from abi import bridge, fix_pairs
from abi.operant import Config
from common.runlog import new_run, write_json
from common.seeding import stream

TAU_V = 2000.0                 # ms, critic trace (protocol: fixed)
TRIAL_MS = 350                 # cue window 50 + pause 300
CONDS = {"j0": {}, "j2": {"j": 2}, "j5": {"j": 5}, "p0.2": {"p": 0.2}, "p0.05": {"p": 0.05}, "k3": {"k": 3}}
ARMS = ("CR", "BA", "off")


class FastBrain(fix_pairs.Brain):
    """fix_pairs.Brain(n_extra=N_BUILT, all extra channels silent), without simulating the silent neurons."""

    def __init__(self, cfg: Config, seed: int, arm: str, mechs=("B", "A"), n_silent: int = bridge.N_BUILT):
        super().__init__(cfg, seed, arm, n_extra=0, m=2, mechs=mechs)
        c, nm = cfg, self.nm
        n_act = self.nc                                            # 80 active cue neurons
        n_all = (2 + n_silent) * c.n_cue
        w_all = stream(seed, "operant.wiring").uniform(0.0, c.w_init, n_all * nm)   # the full brain's one draw
        assert np.array_equal(w_all[:n_act * nm][self._order_check()], self.net.w[self._k])
        self._ws = w_all[n_act * nm:].copy()                       # silent pre x motor, pre-major like the net
        self._post_s = np.tile(np.arange(nm), n_all - n_act)
        self._post_all = np.concatenate([self._post, self._post_s])
        self._n_all = np.bincount(self._post_all, minlength=nm).astype(float)
        self._s0_all = np.bincount(self._post_all, weights=np.concatenate([self.net.w[self._k], self._ws]),
                                   minlength=nm)

    def _order_check(self) -> np.ndarray:
        """Index of each plastic synapse (net order) in the wiring draw (pre-major, post-minor)."""
        net = self.net
        return net.syn_pre[self._k] * self.nm + (net.syn_post[self._k] - self.nc)

    def choose(self, cue: int, extra_on=None) -> int:
        return super().choose(cue, None)                           # silent channels add no current

    def _normalise(self) -> None:
        """Mechanism A over active + silent inputs, same arithmetic and summation order as the full brain."""
        net, w_max = self.net, self.cfg.w_max
        wa = net.w[self._k]
        s = np.bincount(self._post_all, weights=np.concatenate([wa, self._ws]), minlength=self.nm)
        shift = (self._s0_all - s) / self._n_all
        net.w[self._k] = np.clip(wa + shift[self._post], 0.0, w_max)
        self._ws = np.clip(self._ws + shift[self._post_s], 0.0, w_max)


class CriticBrain(FastBrain):
    def __init__(self, cfg: Config, seed: int, arm: str, kappa: float = 0.0, eta: float = 0.0,
                 tau_v: float = TAU_V):
        assert arm in ("external", "off")
        super().__init__(cfg, seed, arm)
        self.kappa, self.eta = kappa, eta
        self.decay = math.exp(-TRIAL_MS / tau_v)
        self.wv = np.zeros((2, self.m))                            # critic weights, channel x pool
        self.ev = np.zeros((2, self.m))                            # critic eligibility
        self.r_bar = 0.0
        self._last = (0, 0)

    def choose(self, cue: int, extra_on=None) -> int:
        a = super().choose(cue)
        self.ev *= self.decay
        self.ev[cue, a] += 1.0
        self._last = (cue, a)
        return a

    def outcome(self, fed: bool) -> float:
        """bridge.Brain.outcome (arm external / off) with the critic's value added to the signal, then A."""
        c, net = self.cfg, self.net
        V = float(self.wv[self._last])
        signal = (c.da_fixed if fed else 0.0) + c.da_fixed * self.kappa * V
        da = signal
        if c.baseline_tau > 0:
            da = signal - self.baseline
            self.baseline += (signal - self.baseline) / c.baseline_tau
        net.I_ext[:] = 0.0
        pulse = np.zeros(c.iti_ms)
        pulse[0] = da
        net.run(c.iti_ms, da_pulse=pulse, record_cap=4000)
        if "A" in self.mechs:
            self._normalise()
        r = 1.0 if fed else 0.0
        if self.eta:
            self.wv = np.clip(self.wv + self.eta * (r - self.r_bar) * self.ev, 0.0, 1.0)
        self.r_bar += (r - self.r_bar) / c.baseline_tau
        return da


def life(job) -> dict:
    """fix_f2a_ba.life (silent conditions), learn phase only, with the critic brain."""
    seed, arm, cond, kappa, eta = job
    f = CONDS[cond]
    t0 = time.perf_counter()
    k_, e_ = (kappa, eta) if arm == "CR" else (0.0, 0.0)
    brain = CriticBrain(Config(), seed, "off" if arm == "off" else "external", kappa=k_, eta=e_)
    sched = stream(seed, "bridge.schedule")
    luck = stream(seed, "bridge.reward")
    noise = stream(seed, "bridge.noise")
    rule = bridge.RewardRule(luck, f.get("p", 1.0), f.get("j", 0), f.get("k", 1))
    name, trials, target = bridge.PHASES[0]
    correct = np.zeros(trials, bool)
    given = 0
    for t in range(trials):
        cue = int(sched.integers(2))
        noise.random(bridge.N_BUILT)                               # same draw as an F3 life; all channels silent
        a = brain.choose(cue)
        ok = a == target[cue]
        fed = rule.step(ok)
        brain.outcome(fed)
        correct[t] = ok
        given += fed
    return {"seed": seed, "arm": arm, "cond": cond, "kappa": k_, "eta": e_,
            "learn": {**bridge._phase_record(correct, given), "weights": brain.weights()},
            "critic_w": brain.wv.round(3).tolist(), "wall_s": time.perf_counter() - t0}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--conds", nargs="+", required=True, choices=list(CONDS))
    ap.add_argument("--arms", nargs="+", required=True, choices=ARMS)
    ap.add_argument("--kappa", type=float, default=0.0)
    ap.add_argument("--eta", type=float, default=0.0)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    if any(0 <= s <= 9 for s in a.seeds):
        raise SystemExit("evaluation seeds 0-9 are not part of this protocol")
    jobs = [(s, arm, c, a.kappa, a.eta) for c in a.conds for arm in a.arms for s in a.seeds
            if not (arm == "off" and c != "j0")]
    run = new_run("abi_critic", vars(a), a.tag)
    res = []
    for job in jobs:                                               # one process (other sessions share the CPU)
        r = life(job)
        res.append(r)
        L = r["learn"]
        w = [[round(x, 2) for x in row] for row in L["weights"]["cue"]]
        print(f"{r['arm']:3s} {r['cond']:6s} seed {r['seed']:3d}  correct {L['correct']:.2f}  rewards {L['rewards']}"
              f"  actor w {w}  critic w {r['critic_w']}  ({r['wall_s']:.0f}s)", flush=True)
        write_json(run / "results.json", res)
    print()
    for c in a.conds:
        for arm in a.arms:
            rs = sorted((r for r in res if r["cond"] == c and r["arm"] == arm), key=lambda r: r["seed"])
            if rs:
                v = [r["learn"]["correct"] for r in rs]
                print(f"== {arm:3s} {c:6s} pass {sum(x >= bridge.PASS for x in v)}/{len(v)}  mean {np.mean(v):.2f}"
                      f"  per seed {[round(x, 2) for x in v]}")
    print(run)


if __name__ == "__main__":
    main()
