"""Sparse random expansion layer (mushroom-body / Kenyon-cell style) between sensory neurons and motor pools.

Protocol and criteria: research/PROTOCOL_EXPAND.md (committed before this file, 0971402).

    sensory neurons --(FIXED, f random inputs per cell, weight w_in)--> H (n_h RS cells, sparse)
    H --(PLASTIC, all-to-all, U(0, w_h_init) in one call)--> motor pools (+ fixed lateral inhibition)
  No sensory -> motor synapses. Plasticity on H -> motor: dopamine-gated STDP of abi/net.py plus
    B  after the choice window, eligibility onto every non-chosen pool is set to 0          (abi/fix_f3.py)
    A  after every trial, each motor neuron's plastic inputs are shifted by one common amount
       so their sum returns to its birth value, then clipped to [0, w_max]                   (abi/fix_f3.py)
  Sparseness: a fixed FS pool driven by every H cell inhibits every H cell (global feedback inhibition, as the
  GGN does for Kenyon cells), on top of a threshold set by w_in.

    python -m abi.expand --seeds 100 101 --conds base --arms external off --workers 1
"""
from __future__ import annotations

import argparse
import time
from dataclasses import dataclass

import numpy as np

from abi import bridge
from abi.operant import Config
from common.runlog import new_run, write_json
from common.seeding import stream


@dataclass
class HConfig:
    n_h: int = 2000           # expansion cells
    f: int = 8                # fixed random sensory inputs per H cell
    w_in: float = 1.9         # sensory -> H weight (1.75-1.9: ~3-4% of H per cue, seed 100 probe)
    n_hi: int = 10            # FS cells of the H feedback-inhibition pool (0 = none)
    w_hi: float = 1.0         # H -> FS
    w_ih: float = 2.0         # FS -> H (inhibitory, applied as -w_ih)
    w_h_init: float = 0.1     # H -> motor initial weights ~ U(0, w_h_init), one call
    mechs: tuple = ("B", "A")


def expansion_synapses(seed: int, n_sens: int, h0: int, hc: HConfig):
    """Fixed sensory -> H wiring: every H cell draws f distinct sensory neurons (stream `expand.wiring`)."""
    rng = stream(seed, "expand.wiring")
    src = np.stack([rng.choice(n_sens, hc.f, replace=False) for _ in range(hc.n_h)])
    pre = src.ravel()
    post = np.repeat(h0 + np.arange(hc.n_h), hc.f)
    return pre, post, np.full(len(pre), hc.w_in), src


def h_inhibition(h0: int, i0: int, hc: HConfig):
    if hc.n_hi == 0:
        return [], [], []
    hs, fs = h0 + np.arange(hc.n_h), i0 + np.arange(hc.n_hi)
    return ([np.repeat(hs, hc.n_hi), np.repeat(fs, hc.n_h)], [np.tile(fs, hc.n_h), np.tile(hs, hc.n_hi)],
            [np.full(hc.n_h * hc.n_hi, hc.w_hi), np.full(hc.n_h * hc.n_hi, -hc.w_ih)])


class Brain:
    """The bridge brain (abi/bridge.py) with sensory -> motor replaced by sensory -> H -> motor."""

    def __init__(self, cfg: Config, seed: int, arm: str, n_extra: int = 0, m: int = 2, hc: HConfig | None = None,
                 direct: bool = False):
        from abi.net import MODE_DA, MODE_NONE, Network, Plasticity
        self.cfg, self.arm, self.m, self.hc = c, _, _, hc = cfg, arm, m, hc or HConfig()
        n_ch = 2 + n_extra
        nc, nh, nm = n_ch * c.n_cue, hc.n_h, m * c.n_motor
        ni = m * c.n_inh if c.w_inh > 0 else 0
        self.nc, self.nh, self.nm = nc, nh, nm
        self.h0, self.m0 = nc, nc + nh
        i0 = nc + nh + nm                        # motor interneurons, then H interneurons
        self.cue_of = np.repeat(np.arange(n_ch), c.n_cue)
        self.pool = np.repeat(np.arange(m), c.n_motor)
        self.net = net = Network(["RS"] * (nc + nh + nm) + ["FS"] * (ni + hc.n_hi), seed=seed, plasticity=Plasticity(
            mode=MODE_NONE if arm == "off" else MODE_DA, a_plus=c.a_plus, a_minus=c.a_minus, tau_c=c.tau_c,
            tau_d=c.tau_d, da_tonic=c.da_tonic, w_max=c.w_max))
        p0, q0, w0, self.src = expansion_synapses(seed, nc, self.h0, hc)
        rng = stream(seed, "expand.out")
        pre = [p0, np.repeat(self.h0 + np.arange(nh), nm)]
        post = [q0, np.tile(self.m0 + np.arange(nm), nh)]
        w = [w0, rng.uniform(0.0, hc.w_h_init, nh * nm)]          # ONE distribution, one call
        for p in range(m if ni else 0):
            mot = self.m0 + np.flatnonzero(self.pool == p)
            other = self.m0 + np.flatnonzero(self.pool != p)
            inh = i0 + p * c.n_inh + np.arange(c.n_inh)
            pre += [np.repeat(mot, len(inh)), np.repeat(inh, len(other))]
            post += [np.tile(inh, len(mot)), np.tile(other, len(inh))]
            w += [np.full(len(mot) * len(inh), c.w_mi), np.full(len(inh) * len(other), -c.w_inh)]
        a, b, cc = h_inhibition(self.h0, i0 + ni, hc)
        pre, post, w = pre + a, post + b, w + cc
        self.direct = direct
        if direct:                               # PROTOCOL_EXPAND_DIRECT.md: the bridge brain's sensory -> motor
            pre.append(np.repeat(np.arange(nc), nm))
            post.append(np.tile(self.m0 + np.arange(nm), nc))
            w.append(stream(seed, "operant.wiring").uniform(0.0, c.w_init, nc * nm))   # one call, as bridge.py
        net.set_synapses(np.concatenate(pre), np.concatenate(post), np.concatenate(w))
        to_motor = (net.syn_post >= self.m0) & (net.syn_post < self.m0 + nm)
        from_h = (net.syn_pre >= self.h0) & (net.syn_pre < self.m0)
        net.plastic = np.ascontiguousarray(to_motor & (from_h | ((net.syn_pre < nc) if direct else False)))
        self._k = np.flatnonzero(net.plastic)
        self._pre = net.syn_pre[self._k] - self.h0          # < 0 marks a direct (sensory) synapse
        self._is_direct = self._pre < 0
        self._post = net.syn_post[self._k] - self.m0
        self._post_pool = self.pool[self._post]
        self._n_in = np.bincount(self._post, minlength=nm).astype(float)
        self._s0 = np.bincount(self._post, weights=net.w[self._k], minlength=nm)
        self.gain = stream(seed, "operant.cells").uniform(0.8, 1.2, nc) * c.cue_I
        self._rng = stream(seed, "operant.noise")
        self._cap = max(4000, net.N * c.cue_ms)
        self.energy = 0.5
        self.baseline = 0.0
        self.h_active = []                       # fraction of H that spiked, per trial
        self.h_last = np.zeros(nh, bool)
        self.motor_spikes = []

    def choose(self, cue: int, extra_on: np.ndarray | None = None) -> int:
        c, net, nc, nm, m = self.cfg, self.net, self.nc, self.nm, self.m
        net.I_ext[:] = 0.0
        on = self.cue_of == cue
        if extra_on is not None:
            on = on | np.concatenate([np.zeros(2, bool), extra_on])[self.cue_of]
        net.I_ext[:nc] = self.gain * on
        net.I_ext[self.m0:self.m0 + nm] = (c.motor_bias + c.motor_sigma * self._rng.standard_normal(nm)
                                           + c.motor_sigma_pool * self._rng.standard_normal(m)[self.pool])
        _, ids = net.run(c.cue_ms, record_cap=self._cap)
        h = ids[(ids >= self.h0) & (ids < self.m0)] - self.h0
        self.h_last = np.zeros(self.nh, bool)
        self.h_last[h] = True
        self.h_active.append(self.h_last.mean())
        sp = ids[(ids >= self.m0) & (ids < self.m0 + nm)] - self.m0
        self.motor_spikes.append(len(sp))
        n = np.bincount(self.pool[sp], minlength=m)
        best = np.flatnonzero(n == n.max())
        a = int(best[self._rng.integers(len(best))]) if len(best) > 1 else int(best[0])
        if "B" in self.hc.mechs:
            net.elig[self._k[self._post_pool != a]] = 0.0
        return a

    def outcome(self, fed: bool) -> float:
        c, net = self.cfg, self.net
        signal = c.da_fixed if fed else 0.0                       # arm "external" (and "off")
        da = signal
        if c.baseline_tau > 0:
            da = signal - self.baseline
            self.baseline += (signal - self.baseline) / c.baseline_tau
        net.I_ext[:] = 0.0
        pulse = np.zeros(c.iti_ms)
        pulse[0] = da
        net.run(c.iti_ms, da_pulse=pulse, record_cap=max(4000, net.N * 4))
        if "A" in self.hc.mechs:
            s = np.bincount(self._post, weights=net.w[self._k], minlength=self.nm)
            net.w[self._k] = np.clip(net.w[self._k] + ((self._s0 - s) / self._n_in)[self._post], 0.0, c.w_max)
        return da

    def weights(self) -> dict:
        """Mean H -> pool weight of the 'cue cells': H cells with >= 75% of their inputs from that cue's neurons."""
        w = self.net.w[self._k]
        frac = np.stack([(self.cue_of[self.src] == q).mean(1) for q in range(2)])       # (2, n_h)
        out = {"cue": [], "n_cells": []}
        for q in range(2):
            cells = frac[q] >= 0.75
            sel = ~self._is_direct & cells[np.maximum(self._pre, 0)]
            out["cue"].append([float(w[sel & (self._post_pool == j)].mean()) if sel.any() else 0.0
                               for j in range(self.m)])
            out["n_cells"].append(int(cells.sum()))
        if self.direct:
            d = self._is_direct
            cu = self.cue_of[np.minimum(self.net.syn_pre[self._k], self.nc - 1)]   # only read where d
            out["direct_cue"] = [[float(w[d & (cu == q) & (self._post_pool == j)].mean()) for j in range(self.m)]
                                 for q in range(2)]
            s = np.bincount(self._post, weights=w, minlength=self.nm)
            sd = np.bincount(self._post, weights=w * d, minlength=self.nm)
            out["direct_share"] = float(np.mean(sd / np.maximum(s, 1e-9)))
        out["mean"] = float(w.mean())
        out["frac_zero"] = float((w <= 1e-9).mean())
        return out


def life(job) -> dict:
    """bridge.life with the expansion brain; same streams in the same order."""
    seed, arm, cond, hc, direct = (*job, False) if len(job) == 4 else job
    f = bridge.CONDITIONS[cond]
    n = f.get("n", 0)
    f3 = bool(f.get("f3"))
    t0 = time.perf_counter()
    brain = Brain(Config(), seed, arm, n_extra=bridge.N_BUILT if f3 else 0, m=2, hc=hc, direct=direct)
    sched = stream(seed, "bridge.schedule")
    luck = stream(seed, "bridge.reward")
    noise = stream(seed, "bridge.noise")
    active = np.zeros(bridge.N_BUILT, bool)
    if n:
        active[stream(seed, "bridge.noise_channels").choice(bridge.N_BUILT, n, replace=False)] = True
    out = {"seed": seed, "arm": arm, "cond": cond, "hc": vars(hc), "direct": direct, "phases": {}}
    rule = bridge.RewardRule(luck)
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
    out["h_active_mean"] = float(np.mean(brain.h_active))
    out["h_active_range"] = [float(np.min(brain.h_active)), float(np.max(brain.h_active))]
    out["motor_spikes_per_trial"] = float(np.mean(brain.motor_spikes))
    out["energy"] = brain.net.energy()
    out["wall_s"] = time.perf_counter() - t0
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--conds", nargs="+", default=["base"], choices=["base", "F3_n128"])
    ap.add_argument("--arms", nargs="+", default=["external", "off"], choices=["external", "off"])
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE", help="HConfig overrides (debugging)")
    ap.add_argument("--direct", action="store_true", help="PROTOCOL_EXPAND_DIRECT.md: add sensory -> motor")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    if a.direct and a.set:
        raise SystemExit("PROTOCOL_EXPAND_DIRECT.md runs the frozen HConfig only; --set is not allowed")
    if any(0 <= s <= 9 for s in a.seeds):
        raise SystemExit("evaluation seeds 0-9 are not run under PROTOCOL_EXPAND.md")
    if a.workers > 1:
        raise SystemExit("at most 1 worker process for this bench (shared CPU)")
    hc = HConfig()
    for kv in a.set:
        k, v = kv.split("=")
        setattr(hc, k, type(getattr(hc, k))(float(v)) if k != "mechs" else tuple(v.split(",")) if v else ())
    jobs = [(s, arm, c, hc, a.direct) for c in a.conds for arm in a.arms for s in a.seeds]
    run = new_run("abi_expand", {**vars(a), "hc": vars(hc)}, a.tag)
    res = []
    for r in map(life, jobs):
        res.append(r)
        L, R = r["phases"]["learn"], r["phases"]["reversal"]
        w = L["weights"]
        print(f"{r['cond']:8s} {r['arm']:8s} seed {r['seed']:3d}  learn {L['correct']:.2f} reversal {R['correct']:.2f}"
              f"  H active {r['h_active_mean']:.3f} [{r['h_active_range'][0]:.3f},{r['h_active_range'][1]:.3f}]"
              f"  mot/trial {r['motor_spikes_per_trial']:.0f}  w[A] {w['cue'][0][0]:.2f},{w['cue'][0][1]:.2f}"
              f" w[B] {w['cue'][1][0]:.2f},{w['cue'][1][1]:.2f} (cells {w['n_cells']})  w0 {w['frac_zero']:.2f}"
              + (f"  direct A {w['direct_cue'][0][0]:.2f},{w['direct_cue'][0][1]:.2f}"
                 f" B {w['direct_cue'][1][0]:.2f},{w['direct_cue'][1][1]:.2f} share {w['direct_share']:.2f}"
                 if r["direct"] else "") + f"  ({r['wall_s']:.0f}s)", flush=True)
        write_json(run / "results.json", res)
    for c in a.conds:
        for arm in a.arms:
            v = [r["phases"]["learn"]["correct"] for r in res if r["cond"] == c and r["arm"] == arm]
            if v:
                print(f"== {c}/{arm}: learn mean {np.mean(v):.2f}, >= 0.80 on {sum(x >= 0.8 for x in v)}/{len(v)}")
    print(run)


if __name__ == "__main__":
    main()


# ---------------------------------------------------------------------------------------------------- the maze
# Neuron layout [sensory | motor | motor FS | H | H FS], so abi/agent.py's act() runs unchanged (motor at ns:ns+nm,
# H gets no external current). Plastic: H -> motor only; B and A after every world step as in abi/agent_ba.py.
MAZE_H = HConfig(n_h=3000, f=8, w_in=7.5, n_hi=10, w_hi=1.0, w_ih=2.0, w_h_init=0.1)   # w_in probe (frozen arm, seed 100 layout, 300 steps): 6 -> 1.2%, 8 -> 3.3% of H per step
MAZE_ARMS = {"ex_intero": "abi_intero", "ex_frozen": "abi_frozen",
             # PROTOCOL_EXPAND_DIRECT.md step 3: + the D3 agent's own sensory -> motor synapses, one A over both
             "exd_intero": "abi_intero", "exd_frozen": "abi_frozen"}
LEARNING = ("ex_intero", "exd_intero")


class ExpandAgent:
    """abi.agent_ba's D3 maze agent with sensory -> motor replaced by sensory -> H -> motor."""

    def __new__(cls, obs_layout, seed: int = 0, arm: str = "ex_intero", hc: HConfig | None = None,
                cfg=None, bump_dip: bool = True, prior: float = 0.0):
        """cfg / bump_dip: condition switches of research/PROTOCOL_MAZE_SIGNAL.md (defaults = D3, unchanged).
        prior: research/PROTOCOL_INNATE_PRIOR.md (H2, D1) innate visual-taxis prior on the direct path; 0 = C0."""
        from abi.agent import ABIAgent
        from abi.agent_ba import D3
        from abi.net import MODE_DA, MODE_NONE, Network, Plasticity
        from world.config import N_ACTIONS

        class _Agent(ABIAgent):
            # PROTOCOL_MAZE_SIGNAL.md: C2 switch + RAW dopamine by source (the harness sets _info = the world's
            # info of the step that produced obs; it is used for logging only, never for behaviour)
            def _dopamine(self, energy, pain):
                c, prev = self.cfg, self._prev_energy
                if not self.bump_dip and 0.0 < pain <= self.bump_pain + 1e-6:     # obs is float32: 0.1 -> 0.10000000149
                    pain = 0.0                                   # a pure bump: sensed, but no dip
                da = super()._dopamine(energy, pain)
                if prev is not None:
                    info = self._info or {}
                    gain = energy - prev
                    if gain > c.eat_thr:
                        self._log_da("food" if info.get("ate") else "faint_burst" if info.get("fainted")
                                     else "other_burst", c.da_food * gain * (1.0 - prev))
                    if pain > 0.0:
                        self._log_da("faint" if info.get("fainted") else "hazard" if info.get("hurt")
                                     else "bump" if info.get("bumped") else "other_dip", -c.da_pain * pain)
                return da

            def _log_da(self, src, v):
                t = self.raw_da.setdefault(src, [0, 0.0])
                t[0] += 1
                t[1] += v

            def act(self, obs):
                a = super().act(obs)
                self.h_spk += int(self.h_last.sum())
                self.h_steps += 1
                self.h_seen |= self.h_last
                if self.arm in LEARNING:
                    net = self.net
                    net.elig[self._k[self._post_pool != a]] = 0.0                       # B
                    s = np.bincount(self._post, weights=net.w[self._k], minlength=self.n_mot)
                    net.w[self._k] = np.clip(net.w[self._k] + ((self._s0 - s) / self._n_in)[self._post],
                                             0.0, self.cfg.w_max)                        # A
                return a

            def report(self):
                r = super().report()
                w = self.net.w[self._k]
                s = np.bincount(self._post, weights=w, minlength=self.n_mot)
                r.update(h_active_per_step=self.h_spk / max(self.h_steps, 1) / self.hc.n_h,
                         h_ever_active=float(self.h_seen.mean()), w_frac_at_zero=float((w <= 1e-6).mean()),
                         sum_birth=float(self._s0.mean()), sum_now_mean=float(s.mean()),
                         direct_share=float(np.mean(np.bincount(self._post, weights=w * (self.net.syn_pre[self._k] < self.n_sens),
                                                                minlength=self.n_mot) / np.maximum(s, 1e-9))),
                         top5_share=float(np.mean([np.sort(w[self._post == j])[-5:].sum() / max(s[j], 1e-9)
                                                   for j in range(self.n_mot)])))
                if self.prior_mask is not None:                  # H2: prior synapses now / at birth
                    r["prior_w_ratio"] = float(self.net.w[self.prior_mask].sum() / self.prior_w0.sum())
                return r

        if arm not in MAZE_ARMS:
            raise ValueError(f"unknown arm {arm!r}; choose from {tuple(MAZE_ARMS)}")
        hc = hc or MAZE_H
        from world.config import Physics
        ag = _Agent(obs_layout, seed, MAZE_ARMS[arm], cfg or D3)  # builds sensory, motor, gains, noise streams
        ag.bump_dip, ag.bump_pain, ag._info, ag.raw_da = bump_dip, Physics().bump_pain, None, {}
        ag.arm, ag.hc, c = arm, hc, ag.cfg
        ns, nm, ni = ag.n_sens, ag.n_mot, ag.n_inh
        h0 = ns + nm + ni
        net = Network(["RS"] * (ns + nm) + ["FS"] * ni + ["RS"] * hc.n_h + ["FS"] * hc.n_hi, seed=seed,
                      plasticity=Plasticity(mode=MODE_DA if arm in LEARNING else MODE_NONE, a_plus=c.a_plus,
                                            a_minus=c.a_minus, tau_c=c.tau_c, tau_d=c.tau_d,
                                            da_tonic=c.da_tonic, w_max=c.w_max))
        old = ag.net                                              # keep only its fixed motor inhibition
        direct = arm.startswith("exd")
        keep = np.ones(len(old.syn_pre), bool) if direct else old.syn_pre >= ns   # direct: keep sensory -> motor
        p0, q0, w0, ag.src = expansion_synapses(seed, ns, h0, hc)
        rng = stream(seed, "expand.out")
        pre = [old.syn_pre[keep], p0, np.repeat(h0 + np.arange(hc.n_h), nm)]
        post = [old.syn_post[keep], q0, np.tile(ns + np.arange(nm), hc.n_h)]
        w = [old.w[keep], w0, rng.uniform(0.0, hc.w_h_init, hc.n_h * nm)]   # ONE distribution, one call
        a, b, cc = h_inhibition(h0, h0 + hc.n_h, hc)
        net.set_synapses(np.concatenate(pre + a), np.concatenate(post + b), np.concatenate(w + cc))
        ag.prior_mask = ag.prior_w0 = None
        if prior:                                                 # H2 (PROTOCOL_INNATE_PRIOR.md, D1)
            if not direct:
                raise ValueError("the prior lives on the direct sensory -> motor path: use an exd_* arm")
            from world.config import FORWARD, N_TYPES, T_FOOD, TURN_LEFT, TURN_RIGHT
            n, j = obs_layout.n_rays, np.arange(obs_layout.n_rays)
            centre = (n - 1) / 2
            target = np.where(j < centre - 1.5, TURN_LEFT, np.where(j > centre + 1.5, TURN_RIGHT, FORWARD))
            sens_pool = np.full(ns, -1)                           # pool each sensory neuron's prior goes to
            for r in range(n):
                sens_pool[ag.chan == n + r * N_TYPES + T_FOOD] = target[r]
            sel = (net.syn_pre < ns) & (net.syn_post >= ns) & (net.syn_post < ns + nm)
            sel[sel] = sens_pool[net.syn_pre[sel]] == ag.pool[net.syn_post[sel] - ns]
            net.w[sel] = np.clip(net.w[sel] + prior, 0.0, c.w_max)
            ag.prior_mask, ag.prior_w0 = sel, net.w[sel].copy()
        to_motor = (net.syn_post >= ns) & (net.syn_post < ns + nm)
        from_h = (net.syn_pre >= h0) & (net.syn_pre < h0 + hc.n_h)
        net.plastic = np.ascontiguousarray(to_motor & (from_h | ((net.syn_pre < ns) if direct else False)))
        ag.direct = direct
        ag.net = net
        ag._k = np.flatnonzero(net.plastic)
        ag._post = net.syn_post[ag._k] - ns
        ag._post_pool = ag.pool[ag._post]
        ag._n_in = np.bincount(ag._post, minlength=nm).astype(float)
        ag._s0 = np.bincount(ag._post, weights=net.w[ag._k], minlength=nm)
        ag.h_last = np.zeros(hc.n_h, bool)
        ag.h_seen = np.zeros(hc.n_h, bool)
        ag.h_spk = ag.h_steps = 0
        run = net.run

        def _run(T, *args, **kw):                                 # record which H cells spiked this step
            kw["record_cap"] = max(kw.get("record_cap", 0), net.N * T)
            t, ids = run(T, *args, **kw)
            ag.h_last = np.zeros(hc.n_h, bool)
            ag.h_last[ids[(ids >= h0) & (ids < h0 + hc.n_h)] - h0] = True
            return t, ids

        net.run = _run
        assert N_ACTIONS * c.n_motor == nm
        return ag
