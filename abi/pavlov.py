"""Biological validation #4 — Pavlovian conditioning: acquisition, extinction, faster re-acquisition (savings).

The result to reproduce (Pavlov 1927; Napier, Macrae & Kehoe 1992; Bouton 2004, Learn. Mem. 11:485):
  1. Acquisition: a neutral cue (CS, "tone") that predicts food (US) comes to evoke the food response by itself.
  2. Extinction: when the CS is then presented without food, the conditioned response (CR) fades.
  3. Savings: re-pairing CS and food brings the CR back FASTER than it was learned the first time.
  Controls (Rescorla 1967): an UNPAIRED group gets the same CS and food, never together → no CR.
  Motivation: a SATED animal (no hunger) learns nothing — food is only rewarding when it is needed.

Circuit (Izhikevich neurons, local learning only; see abi/net.py):
    CS  (100 RS, "tone")  ──plastic, starts weak──►  R (50 RS, "salivate / approach")
    US  (50 RS, "taste")  ──fixed, innate reflex──►  R
    US  ──fixed × hunger──►  VTA (40 RS pacemakers)       food is rewarding only when hungry
  Dopamine = gain · (VTA spikes in the last 10 ms − tonic baseline) — a phasic burst when (needed) food arrives.
  Tonic dopamine (0.002, Izhikevich 2007) is always present. CS→R synapses learn by dopamine-gated STDP.

Where extinction comes from in this circuit (and the ablation that tests it): without food there is no burst,
only tonic dopamine; the STDP window is LTD-dominant (A− = 1.5 A+), so the CS→R pathway, still co-active, is
slowly depressed. Arm "no_tonic" sets tonic dopamine to 0 during extinction — the CR should then NOT fade.

Logged failure (2026-11-24): a hand-wired "expectation" pathway R → GABA cells → VTA, meant to make dopamine
PAUSE when expected food is omitted (Schultz 1997), did not work in this substrate: the GABA cells fire in
synchronous volleys and the Izhikevich VTA cells rebound after each volley (post-inhibitory rebound), so VTA
firing ROSE (e.g. 5.2 → 7.7 Hz) instead of pausing; tonically active GABA cells driven by the same R volleys
did not help either. This is a known effect, not a limit of the neuron model: synchronous GABA input evokes extra
dopamine-cell spikes while asynchronous input inhibits (Morozova et al. 2016, J Neurophysiol), and Chorley &
Seth (2011) obtained omission dips with these same Izhikevich RS cells and instantaneous synapses through a
precisely timed inhibitory path. The fix to try at ROADMAP rung 4 is desynchronising the GABA population.
Likewise extinction here is the known "unsupervised" bias of R-STDP (Fremaux, Sprekeler & Gerstner 2010) — passive
erasure, which is why savings is absent; models that show savings keep the cue→response weights and learn
extinction in a separate gating/inhibitory pathway (Crossley et al. 2016). Nothing in this file is a new finding.

Noise: thalamic kicks go to CS, R cells only; VTA cells are regular pacemakers (Grace & Bunney 1984) and taste
(US) cells are silent without food, so dopamine is not driven by noise.

    python -m abi.pavlov --seeds 0 1 2
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
from dataclasses import dataclass, replace

import numpy as np

from common.runlog import new_run, write_json
from common.seeding import stream

CHUNK = 10                       # ms; dopamine is read from VTA spikes of the previous 10 ms (a 10 ms latency)

ARMS = ("paired", "unpaired", "no_dopamine", "sated", "no_tonic")
PLAN = {"paired": [("acq", "paired"), ("ext", "none"), ("reacq", "paired")],
        "no_tonic": [("acq", "paired"), ("ext", "none")],
        "unpaired": [("acq", "unpaired")],
        "no_dopamine": [("acq", "paired")],
        "sated": [("acq", "paired")]}


@dataclass
class Config:
    n_cs: int = 100
    n_us: int = 50
    n_r: int = 50
    n_vta: int = 40
    cs_ms: int = 300             # CS on; US starts at CS offset (short-delay conditioning)
    us_ms: int = 100
    iti: tuple = (2500, 3500)    # quiet time before each trial, ms
    acq: int = 60                # trials per phase
    ext: int = 60
    reacq: int = 60
    cs_I: float = 12.0           # input current while the stimulus is on (± 20% per cell): CS ~30 Hz
    us_I: float = 9.0            # US ~23 Hz
    vta_I: tuple = (3.75, 3.9)   # pacemaker drive → ~5 Hz tonic
    p_cs_r: float = 1.0          # connection probability
    w_cs_r: float = 0.4          # initial CS→R weight (CS alone does not drive R)
    w_max: float = 4.0
    p_us_r: float = 0.4
    w_us_r: float = 6.0
    p_us_vta: float = 0.5
    w_us_vta: float = 8.0
    da_gain: float = 0.002       # dopamine per VTA spike above baseline (tuning seed 100: 0.001–0.004 all
                                 # showed savings; 0.002 gives the slowest measurable acquisition)
    hunger: float = 1.0
    thalamic: int = 1            # random 20 mV kicks per ms (background noise, as in abi.distal_reward)
    cr_window: tuple = (20, 300)  # ms after CS onset where the CR is read (before any food)
    criterion_hz: float = 2.0    # CR present when R fires this much above its pre-CS rate (5-trial mean);
                                 # fixed on tuning seed 100 BEFORE the reported seeds were run
    seed: int = 0
    arm: str = "paired"


class Animal:
    def __init__(self, cfg: Config):
        from abi.net import Network, Plasticity
        self.cfg = c = cfg
        sizes = [("cs", c.n_cs), ("us", c.n_us), ("r", c.n_r), ("vta", c.n_vta)]
        self.ix, k = {}, 0
        for name, n in sizes:
            self.ix[name] = np.arange(k, k + n)
            k += n
        self.net = net = Network(["RS"] * k, seed=c.seed, plasticity=Plasticity(w_max=c.w_max))
        rng = stream(c.seed, "pavlov.wiring")
        pre, post, w = [], [], []

        def connect(a, b, p, weight):
            for j in self.ix[b]:
                src = self.ix[a][rng.random(len(self.ix[a])) < p]
                pre.append(src); post.append(np.full(len(src), j)); w.append(np.full(len(src), float(weight)))

        connect("cs", "r", c.p_cs_r, c.w_cs_r)
        connect("us", "r", c.p_us_r, c.w_us_r)
        connect("us", "vta", c.p_us_vta, c.w_us_vta * c.hunger)
        net.set_synapses(*(np.concatenate(x) for x in (pre, post, w)))
        # set_synapses marks every excitatory synapse plastic; only CS→R may learn here
        is_cs = np.isin(net.syn_pre, self.ix["cs"]) & np.isin(net.syn_post, self.ix["r"])
        net.plastic = np.ascontiguousarray(is_cs)
        self.cs_r = np.nonzero(is_cs)[0]
        srng = stream(c.seed, "pavlov.cells")
        self.cs_gain = srng.uniform(0.8, 1.2, c.n_cs)
        self.us_gain = srng.uniform(0.8, 1.2, c.n_us)
        net.I_ext[self.ix["vta"]] = srng.uniform(*c.vta_I, c.n_vta)
        self.is_vta = np.zeros(net.N, bool); self.is_vta[self.ix["vta"]] = True
        self.is_r = np.zeros(net.N, bool); self.is_r[self.ix["r"]] = True
        self.noise_targets = np.concatenate([self.ix["cs"], self.ix["r"]])
        self.phasic = c.arm != "no_dopamine"
        self.vta_prev = 0
        self.base = 0.0
        self.trng = stream(c.seed, f"pavlov.schedule.{c.arm}")

    def step(self, cs: bool, us: bool) -> tuple[int, int]:
        """One CHUNK of time with the given stimuli; returns (R spikes, VTA spikes)."""
        c, net = self.cfg, self.net
        net.I_ext[self.ix["cs"]] = c.cs_I * self.cs_gain if cs else 0.0
        net.I_ext[self.ix["us"]] = c.us_I * self.us_gain if us else 0.0
        da = np.zeros(CHUNK)
        if self.phasic:
            da[0] = c.da_gain * (self.vta_prev - self.base)
        _, ids = net.run(CHUNK, da_pulse=da, thalamic=c.thalamic, record_cap=4000, thal_targets=self.noise_targets)
        nr, nv = int(self.is_r[ids].sum()), int(self.is_vta[ids].sum())
        self.vta_prev = nv
        return nr, nv

    def habituate(self, ms: int = 5000) -> None:
        """Measure the VTA's tonic firing (the dopamine baseline) with no stimuli and no phasic dopamine."""
        phasic, self.phasic = self.phasic, False
        counts = [self.step(False, False)[1] for _ in range(ms // CHUNK)]
        self.phasic = phasic
        self.base = float(np.mean(counts[len(counts) // 2:]))
        self.vta_prev = int(round(self.base))

    def trial(self, food: str) -> dict:
        """food: 'paired' (US at CS offset), 'none' (extinction), 'unpaired' (US ≥ 1 s away from any CS)."""
        c, rng = self.cfg, self.trng
        iti = int(rng.integers(*c.iti)) // CHUNK * CHUNK
        us_at = None                                 # ms into the ITI where an unpaired US is given
        if food == "unpaired":
            us_at = int(rng.integers(1000, iti - 1000 - c.us_ms)) // CHUNK * CHUNK
        pre_len = c.cr_window[1] - c.cr_window[0]
        pre_r = 0
        for t in range(0, iti, CHUNK):
            nr, _ = self.step(False, us_at is not None and us_at <= t < us_at + c.us_ms)
            if t >= iti - pre_len:
                pre_r += nr
        cr_r = vta_cs = 0
        for t in range(0, c.cs_ms, CHUNK):
            nr, nv = self.step(True, False)
            if c.cr_window[0] <= t < c.cr_window[1]:
                cr_r += nr
            vta_cs += nv
        vta_us = 0
        for t in range(0, c.us_ms + 100, CHUNK):     # US window + 100 ms
            vta_us += self.step(False, food == "paired" and t < c.us_ms)[1]
        sec = pre_len / 1000 * c.n_r
        w = self.net.w[self.cs_r]
        return {"cr_hz": cr_r / sec, "pre_hz": pre_r / sec, "cr_net_hz": (cr_r - pre_r) / sec,
                "vta_cs_hz": vta_cs / (c.cs_ms / 1000 * c.n_vta),
                "vta_us_hz": vta_us / ((c.us_ms + 100) / 1000 * c.n_vta),
                "w_cs_r": float(w.mean()), "w_cs_r_p90": float(np.percentile(w, 90))}


def first_crossing(cr: list[float], crit: float, above: bool, k: int = 5) -> int | None:
    """First trial (1-based) at which the k-trial moving mean of the net CR is ≥ crit (above) or < crit."""
    for i in range(k, len(cr) + 1):
        m = float(np.mean(cr[i - k:i]))
        if (m >= crit) if above else (m < crit):
            return i
    return None


def life(cfg: Config) -> dict:
    a = Animal(cfg)
    a.habituate()
    n = {"acq": cfg.acq, "ext": cfg.ext, "reacq": cfg.reacq}
    trials, summary = [], {}
    for phase, food in PLAN[cfg.arm]:
        if n[phase] == 0:
            continue
        if phase == "ext" and cfg.arm == "no_tonic":
            a.net.p.da_tonic = 0.0
        crs = []
        for i in range(n[phase]):
            r = a.trial(food)
            r.update(phase=phase, trial=i + 1)
            trials.append(r)
            crs.append(r["cr_net_hz"])
        summary[phase] = {"first10_cr": float(np.mean(crs[:10])), "last10_cr": float(np.mean(crs[-10:])),
                          "to_criterion": first_crossing(crs, cfg.criterion_hz, above=(phase != "ext")),
                          "w_end": trials[-1]["w_cs_r"]}
    return {"seed": cfg.seed, "arm": cfg.arm, "summary": summary, "energy": a.net.energy(),
            "vta_base_hz": a.base / (CHUNK / 1000 * cfg.n_vta), "trials": trials}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--arms", nargs="+", default=list(ARMS))
    ap.add_argument("--trials", type=int, default=60, help="trials per phase")
    ap.add_argument("--workers", type=int, default=2)        # CLAUDE.md: at most 2 worker processes
    args = ap.parse_args()
    cfgs = [replace(Config(), seed=s, arm=arm, acq=args.trials, ext=args.trials, reacq=args.trials,
                    hunger=0.0 if arm == "sated" else 1.0)
            for s in args.seeds for arm in args.arms]
    run = new_run("abi_pavlov", vars(args))
    with mp.Pool(min(args.workers, len(cfgs))) as p:
        res = p.map(life, cfgs)
    write_json(run / "results.json", res)
    print("net CR = R rate in CS window - pre-CS rate (Hz); (n) = trials to criterion "
          f"({Config.criterion_hz} Hz, 5-trial mean; extinction: below it)")
    for r in sorted(res, key=lambda r: (ARMS.index(r["arm"]), r["seed"])):
        s = r["summary"]
        line = f"{r['arm']:12s} seed {r['seed']}  VTA {r['vta_base_hz']:4.1f} Hz  "
        for ph in ("acq", "ext", "reacq"):
            if ph in s:
                line += f"{ph} {s[ph]['first10_cr']:5.1f}->{s[ph]['last10_cr']:5.1f} ({s[ph]['to_criterion']})  "
        line += f"| {r['energy']['rate_hz_per_neuron']:.1f} Hz/neuron"
        print(line)
    print(run)


if __name__ == "__main__":
    main()
