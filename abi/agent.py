"""Rung 1 in the world: an ABI brain that lives in the 2D world (protocol: research/PROTOCOL_RUNG1_WORLD.md).

What is innate (declared in the protocol, nothing else):
  1. Sensory encoding. Every observation entry is a "channel" that drives its own few RS neurons with a current
     proportional to the entry: ray closeness (1 - distance), ray type one-hot, smell, touch, hunger
     (1 - energy), pain, last action. No channel is treated differently from another of its kind.
  2. Five motor pools (one per action). The action of a world step is the pool with the most spikes during
     that step's `step_ms` of brain time; ties are broken at random.
  3. Interoception -> dopamine. Computed from the `energy` and `pain` entries only (see `_dopamine`).
  4. Noise: every motor neuron gets a fresh random current each world step, so a newborn acts at random.
  3b. (Protocol deviation D2, 2026-11-25) Optional reward baseline: the dopamine of item 3 minus its own slow
     running average (`baseline_tau` world steps).
  5. (Protocol deviation D1, 2026-11-25) Lateral inhibition between the motor pools: each pool excites its own
     `n_inh` fast-spiking interneurons (weight `w_mi`), which inhibit every motor neuron of the four OTHER pools
     (weight -`w_inh`). Fixed, all-to-all, identical for all pools. `w_inh = 0` builds no interneurons at all.

What is learned: every sensory -> motor synapse (all-to-all), by dopamine-gated STDP with an eligibility trace
(abi/net.py, Izhikevich 2007). Initial weights are i.i.d. draws from ONE uniform distribution, made in a single
call for all synapses, so no direction, object type or sense starts with a preference
(tests/test_rung1.py checks this; arm `abi_frozen` must behave like the random agent).

The agent reads the observation vector only. It has no `bind`, never sees the World, positions or `info`.

Arms:
  abi_intero        dopamine burst = da_food x energy gain x hunger before eating; dip = da_pain x pain
  abi_external      fixed burst for every energy gain, fixed dip for every pain event (no hunger scaling)
  abi_frozen        same wiring and noise, plasticity off
  abi_intero_noinh  abi_intero with the lateral inhibition removed (control required by deviation D1)
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from common.seeding import stream
from world.config import N_ACTIONS, N_TYPES

ARMS = ("abi_intero", "abi_external", "abi_frozen", "abi_intero_noinh")


@dataclass
class Config:
    step_ms: int = 20            # brain time per world step
    n_per: int = 2               # neurons per vision channel (32 closeness + 32 x 8 type channels)
    n_scalar: int = 8            # neurons per scalar channel (smell, touch, hunger, pain, each last-action bit)
    n_motor: int = 20            # neurons per motor pool
    sens_I: float = 20.0         # current into a sensory neuron at channel value 1 (x 0.8..1.2 per cell)
    motor_bias: float = 3.5      # mean noise current into motor neurons
    motor_sigma: float = 3.0     # s.d. of the noise current, redrawn every world step
    motor_sigma_pool: float = 0.0   # s.d. of a noise current shared by the whole pool (same for all pools)
    w_init: float = 0.1          # initial weights ~ U(0, w_init), one draw for all synapses
    w_max: float = 6.0
    a_plus: float = 0.1
    a_minus: float = 0.15
    tau_c: float = 1000.0        # eligibility trace, ms
    tau_d: float = 200.0         # dopamine clearance, ms
    da_tonic: float = 0.002
    eat_thr: float = 0.05        # an energy rise larger than this is "I was fed"
    da_food: float = 1.0         # abi_intero: burst = da_food x gain x hunger
    da_pain: float = 0.5         # abi_intero: dip = da_pain x pain (fainting: +0.3 x 1 gain, pain 1 -> net dip)
    da_fixed_burst: float = 0.175   # abi_external (= da_food x 0.35 x hunger 0.5)
    da_fixed_dip: float = 0.25      # abi_external
    baseline_tau: float = 0.0    # D2: world steps of the running average subtracted from dopamine (0 = off)
    n_inh: int = 5               # D1: interneurons per motor pool
    w_mi: float = 8.0            # D1: motor -> own interneurons
    w_inh: float = 0.0           # D1: interneuron -> motor neurons of the other pools (0 = no inhibition)


class ABIAgent:
    def __init__(self, obs_layout, seed: int = 0, arm: str = "abi_intero", cfg: Config | None = None):
        from abi.net import MODE_DA, MODE_NONE, Network, Plasticity
        if arm not in ARMS:
            raise ValueError(f"unknown arm {arm!r}; choose from {ARMS}")
        cfg = cfg or Config()
        if arm == "abi_intero_noinh":
            cfg = replace(cfg, w_inh=0.0)
        self.L, self.arm, self.cfg = obs_layout, arm, cfg
        self._intero = arm in ("abi_intero", "abi_intero_noinh")
        c, n_rays = self.cfg, obs_layout.n_rays
        n_vis = n_rays * (1 + N_TYPES)
        n_sca = 4 + N_ACTIONS
        # channel index of every sensory neuron; channels are laid out exactly like the observation vector
        self.chan = np.concatenate([np.repeat(np.arange(n_vis), c.n_per),
                                    np.repeat(n_vis + np.arange(n_sca), c.n_scalar)])
        self.n_sens = ns = len(self.chan)
        self.n_mot = nm = N_ACTIONS * c.n_motor
        self.n_inh = ni = N_ACTIONS * c.n_inh if c.w_inh > 0 else 0
        self.pool = np.repeat(np.arange(N_ACTIONS), c.n_motor)
        mode = MODE_NONE if arm == "abi_frozen" else MODE_DA
        self.net = net = Network(["RS"] * (ns + nm) + ["FS"] * ni, seed=seed, plasticity=Plasticity(
            mode=mode, a_plus=c.a_plus, a_minus=c.a_minus, tau_c=c.tau_c, tau_d=c.tau_d,
            da_tonic=c.da_tonic, w_max=c.w_max))
        rng = stream(seed, "abi.agent.wiring")
        pre = [np.repeat(np.arange(ns), nm)]
        post = [np.tile(ns + np.arange(nm), ns)]
        w = [rng.uniform(0.0, c.w_init, ns * nm)]                 # ONE distribution, one call
        for p in range(N_ACTIONS if ni else 0):                   # D1: the same fixed wiring for every pool
            mot = ns + np.flatnonzero(self.pool == p)
            others = ns + np.flatnonzero(self.pool != p)
            inh = ns + nm + p * c.n_inh + np.arange(c.n_inh)
            pre += [np.repeat(mot, len(inh)), np.repeat(inh, len(others))]
            post += [np.tile(inh, len(mot)), np.tile(others, len(inh))]
            w += [np.full(len(mot) * len(inh), c.w_mi), np.full(len(inh) * len(others), -c.w_inh)]
        net.set_synapses(np.concatenate(pre), np.concatenate(post), np.concatenate(w))
        net.plastic = np.ascontiguousarray(net.syn_pre < ns)       # only sensory -> motor synapses learn
        self.gain = stream(seed, "abi.agent.cells").uniform(0.8, 1.2, ns) * c.sens_I
        self._rng = stream(seed, "abi.agent.noise")
        self._prev_energy = None
        self._baseline = 0.0
        self._x = np.zeros(n_vis + n_sca)
        self.actions = np.zeros(N_ACTIONS, np.int64)
        self.da_pos = self.da_neg = 0.0
        self.motor_spikes = 0
        self.winner_spikes = 0

    def _dopamine(self, energy: float, pain: float) -> float:
        c, da = self.cfg, 0.0
        if self._prev_energy is not None:
            gain = energy - self._prev_energy
            if gain > c.eat_thr:
                da += c.da_food * gain * (1.0 - self._prev_energy) if self._intero else c.da_fixed_burst
            if pain > 0.0:
                da -= c.da_pain * pain if self._intero else c.da_fixed_dip
        self._prev_energy = energy
        return da

    def act(self, obs: np.ndarray) -> int:
        L, c, net, ns, nm = self.L, self.cfg, self.net, self.n_sens, self.n_mot
        da = self._dopamine(float(obs[L.energy]), float(obs[L.pain]))
        if c.baseline_tau > 0:                    # D2: what matters is the signal relative to its own average
            signal = da
            da = signal - self._baseline
            self._baseline += (signal - self._baseline) / c.baseline_tau
        if da > 0:
            self.da_pos += da
        else:
            self.da_neg += da
        x = self._x
        x[:] = obs[:len(x)]                       # same order as the observation vector
        x[L.ray_dist] = 1.0 - obs[L.ray_dist]     # closeness
        x[L.energy] = 1.0 - obs[L.energy]         # hunger
        net.I_ext[:ns] = self.gain * x[self.chan]
        net.I_ext[ns:ns + nm] = c.motor_bias + c.motor_sigma * self._rng.standard_normal(nm)
        if c.motor_sigma_pool > 0:
            net.I_ext[ns:ns + nm] += c.motor_sigma_pool * self._rng.standard_normal(N_ACTIONS)[self.pool]
        pulse = np.zeros(c.step_ms)
        pulse[0] = da
        _, ids = net.run(c.step_ms, da_pulse=pulse, record_cap=4000)
        m = ids[(ids >= ns) & (ids < ns + nm)] - ns
        counts = np.bincount(self.pool[m], minlength=N_ACTIONS)
        self.motor_spikes += len(m)
        self.winner_spikes += int(counts.max())
        best = np.flatnonzero(counts == counts.max())
        a = int(best[self._rng.integers(len(best))])
        self.actions[a] += 1
        return a

    def report(self) -> dict:
        """Energy bill and a few diagnostics (read by the harness after the life, never by the agent)."""
        w = self.net.w[self.net.plastic]
        steps = max(int(self.actions.sum()), 1)
        return {"energy": self.net.energy(), "n_neurons": int(self.net.N), "n_synapses": int(len(self.net.w)),
                "w_mean": float(w.mean()), "w_frac_at_max": float((w >= 0.99 * self.cfg.w_max).mean()),
                "actions": self.actions.tolist(), "motor_spikes_per_step": self.motor_spikes / steps,
                "winner_share": self.winner_spikes / max(self.motor_spikes, 1),
                "da_pos": self.da_pos, "da_neg": self.da_neg}
