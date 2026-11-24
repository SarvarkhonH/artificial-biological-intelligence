"""ABI substrate: spiking neurons + biological synaptic plasticity (no backprop, no layers, no loss function).

Neurons — Izhikevich (2003), "Simple model of spiking neurons", IEEE Trans. Neural Networks 14:1569:
    v' = 0.04 v² + 5 v + 140 − u + I        u' = a (b v − u)        if v ≥ 30 mV: v ← c, u ← u + d
  with (a, b, c, d) choosing the cell type (regular spiking, fast spiking, bursting, ...). dt = 1 ms (v in two 0.5 ms halves).

Synapses — current-based, 1 ms conduction delay (simplification: real axons 1–20 ms).

Plasticity — local only. Spike-timing-dependent plasticity (Bi & Poo 1998) with exponential traces:
    pre spike  → synapse gets  −A_minus · post_trace     (post fired first: depress)
    post spike → synapse gets  +A_plus  · pre_trace      (pre fired first: potentiate)
  mode "stdp":      the change goes straight into the weight.
  mode "dopamine":  it goes into a slow eligibility trace c (τ_c = 1 s); the weight moves by c · dopamine.
                    Izhikevich (2007), "Solving the distal reward problem through linkage of STDP and dopamine
                    signaling", Cerebral Cortex 17:2443 — a three-factor rule (Frémaux & Gerstner 2016).
  Weights of excitatory synapses stay in [0, w_max]; inhibitory synapses are fixed.

Energy is counted the biological way: spikes and synaptic events (each costs ATP in a real brain).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from numba import njit

from common.seeding import stream

# Izhikevich (2003) cell types: (a, b, c, d)
CELL = {
    "RS": (0.02, 0.2, -65.0, 8.0),    # regular spiking (excitatory cortex, adapts)
    "IB": (0.02, 0.2, -55.0, 4.0),    # intrinsically bursting
    "CH": (0.02, 0.2, -50.0, 2.0),    # chattering
    "FS": (0.1, 0.2, -65.0, 2.0),     # fast spiking (inhibitory interneuron)
    "LTS": (0.02, 0.25, -65.0, 2.0),  # low-threshold spiking
}
MODE_NONE, MODE_STDP, MODE_DA = 0, 1, 2


@dataclass
class Plasticity:
    mode: int = MODE_DA
    a_plus: float = 0.1          # Izhikevich (2007): STDP amplitudes into the eligibility trace
    a_minus: float = 0.15
    tau_plus: float = 20.0       # ms
    tau_minus: float = 20.0
    tau_c: float = 1000.0        # eligibility trace, ms
    tau_d: float = 200.0         # dopamine clearance, ms
    da_tonic: float = 0.002      # background dopamine (Izhikevich 2007)
    w_max: float = 4.0
    stdp_lr: float = 0.1         # mode "stdp": weight change per unit of STDP


@njit(cache=True)
def _seed(s):
    np.random.seed(s)


@njit(cache=True)
def _run(T, v, u, a, b, c, d, exc, I_next, I_ext,
         out_ptr, out_post, w, in_ptr, in_syn, syn_pre, plastic,
         x_pre, y_post, elig, da_state, da_pulse,
         mode, a_plus, a_minus, dec_plus, dec_minus, dec_c, dec_d, da_tonic, w_max, stdp_lr,
         thalamic, thal_amp, thal_targets, spk_t, spk_i, n_spk_cap):
    """Simulate T ms. Returns (number of spikes recorded, synaptic events, dopamine at end)."""
    N = v.shape[0]
    n = 0
    syn_events = 0
    D = da_state[0]
    for t in range(T):
        I = I_next.copy()
        for i in range(N):
            I[i] += I_ext[i]
            I_next[i] = 0.0
        if thalamic > 0:                       # random thalamic drive: `thalamic` random neurons get a kick
            nt = thal_targets.shape[0]         # (eligible neurons; default all → identical random stream)
            for _k in range(thalamic):
                I[thal_targets[np.random.randint(nt)]] += thal_amp
        # membrane: 10 Euler sub-steps of 0.1 ms for BOTH v and u. (Izhikevich's own 1 ms scheme — two v
        # half-steps, one u step — distorts fast-spiking cells: FS fired 63 Hz irregularly vs 136 Hz regular
        # in a 0.01 ms reference; tests/test_abi.py::test_matches_fine_reference keeps this honest.)
        spiked = np.zeros(N, np.bool_)
        for i in range(N):
            vi = v[i]
            ui = u[i]
            for _s in range(10):
                vi += 0.1 * (0.04 * vi * vi + 5.0 * vi + 140.0 - ui + I[i])
                ui += 0.1 * a[i] * (b[i] * vi - ui)
                if vi >= 30.0:                 # reset and KEEP integrating the rest of the ms (skipping it
                    spiked[i] = True           # added a false ~0.5 ms refractory period to every spike)
                    vi = c[i]
                    ui += d[i]
            v[i] = vi
            u[i] = ui
        # spikes
        for i in range(N):
            if spiked[i]:
                if n < n_spk_cap:
                    spk_t[n] = t
                    spk_i[n] = i
                n += 1
                # outgoing: deliver current next ms; depress (post fired before this pre spike)
                for k in range(out_ptr[i], out_ptr[i + 1]):
                    I_next[out_post[k]] += w[k]
                    syn_events += 1
                    if mode != 0 and plastic[k]:
                        dw = -a_minus * y_post[out_post[k]]
                        if mode == 1:
                            w[k] = min(max(w[k] + stdp_lr * dw, 0.0), w_max)
                        else:
                            elig[k] += dw
                # incoming: potentiate (pre fired before this post spike)
                if mode != 0:
                    for q in range(in_ptr[i], in_ptr[i + 1]):
                        k = in_syn[q]
                        if plastic[k]:
                            dw = a_plus * x_pre[syn_pre[k]]
                            if mode == 1:
                                w[k] = min(max(w[k] + stdp_lr * dw, 0.0), w_max)
                            else:
                                elig[k] += dw
        # traces: decay, then add this ms's spikes (after use, so a neuron never pairs with its own spike)
        for i in range(N):
            x_pre[i] *= dec_plus
            y_post[i] *= dec_minus
            if spiked[i]:
                x_pre[i] += 1.0
                y_post[i] += 1.0
        # dopamine
        D = D * dec_d + da_pulse[t]
        # three-factor update every 10 ms, as in Izhikevich (2007): w += (tonic + DA) · c ; c decays with tau_c
        if mode == 2 and t % 10 == 9:
            decay10 = dec_c ** 10
            for k in range(w.shape[0]):
                if plastic[k]:
                    w[k] = min(max(w[k] + (da_tonic + D) * elig[k], 0.0), w_max)
                    elig[k] *= decay10
    da_state[0] = D
    return n, syn_events


class Network:
    """A population of Izhikevich neurons with sparse synapses and biological plasticity."""

    def __init__(self, cell_types: list[str], seed: int = 0, plasticity: Plasticity | None = None):
        self.N = len(cell_types)
        self.p = plasticity or Plasticity()
        self.rng = stream(seed, "abi.net")
        _seed(int(self.rng.integers(2**31 - 1)))
        prm = np.array([CELL[t] for t in cell_types])
        self.a, self.b, self.c, self.d = (prm[:, i].copy() for i in range(4))
        self.exc = np.array([t in ("RS", "IB", "CH") for t in cell_types])
        self.v = np.full(self.N, -65.0)
        self.u = self.b * self.v
        self.I_next = np.zeros(self.N)
        self.I_ext = np.zeros(self.N)
        self.x_pre = np.zeros(self.N)
        self.y_post = np.zeros(self.N)
        self.da = np.zeros(1)
        self.t = 0
        self.spikes_total = 0
        self.syn_events_total = 0
        self.set_synapses(np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0))

    # ------------------------------------------------------------------ wiring
    def set_synapses(self, pre: np.ndarray, post: np.ndarray, w: np.ndarray) -> None:
        order = np.lexsort((post, pre))
        self.syn_pre = np.ascontiguousarray(pre[order], np.int64)
        self.syn_post = np.ascontiguousarray(post[order], np.int64)
        self.w = np.ascontiguousarray(w[order], np.float64)
        self.plastic = np.ascontiguousarray(self.exc[self.syn_pre])        # only excitatory synapses learn
        self.out_ptr = np.zeros(self.N + 1, np.int64)
        np.add.at(self.out_ptr, self.syn_pre + 1, 1)
        self.out_ptr = np.cumsum(self.out_ptr)
        self.in_syn = np.ascontiguousarray(np.argsort(self.syn_post, kind="stable"), np.int64)
        self.in_ptr = np.zeros(self.N + 1, np.int64)
        np.add.at(self.in_ptr, self.syn_post + 1, 1)
        self.in_ptr = np.cumsum(self.in_ptr)
        self.elig = np.zeros(len(self.w))

    def synapse_index(self, pre: int, post: int) -> int:
        lo, hi = self.out_ptr[pre], self.out_ptr[pre + 1]
        hits = np.nonzero(self.syn_post[lo:hi] == post)[0]
        return int(lo + hits[0]) if len(hits) else -1

    @classmethod
    def random_cortex(cls, n_exc: int = 800, n_inh: int = 200, m: int = 100, seed: int = 0,
                      plasticity: Plasticity | None = None, w_exc: float = 1.0, w_inh: float = -1.0) -> "Network":
        """Izhikevich-style cortical sheet: excitatory RS cells project anywhere, FS interneurons only to
        excitatory cells; m random targets per neuron (no self-connections)."""
        net = cls(["RS"] * n_exc + ["FS"] * n_inh, seed, plasticity)
        rng = net.rng
        N = net.N
        pre, post, w = [], [], []
        for i in range(N):
            pool = np.arange(N) if i < n_exc else np.arange(n_exc)
            pool = pool[pool != i]
            tgt = rng.choice(pool, size=min(m, len(pool)), replace=False)
            pre.append(np.full(len(tgt), i))
            post.append(tgt)
            w.append(np.full(len(tgt), w_exc if i < n_exc else w_inh))
        net.set_synapses(np.concatenate(pre), np.concatenate(post), np.concatenate(w))
        return net

    # ------------------------------------------------------------------ running
    def run(self, T: int, da_pulse: np.ndarray | None = None, thalamic: int = 0, thal_amp: float = 20.0,
            record_cap: int = 2_000_000, thal_targets: np.ndarray | None = None):
        """Simulate T ms; returns (spike_times_ms, neuron_ids) for this chunk (absolute times).
        thal_targets: neurons that may receive thalamic kicks (default: all)."""
        p = self.p
        da = np.zeros(T) if da_pulse is None else np.asarray(da_pulse, np.float64)
        if thal_targets is None:
            if getattr(self, "_all", None) is None or len(self._all) != self.N:
                self._all = np.arange(self.N, dtype=np.int64)
            thal_targets = self._all
        thal_targets = np.ascontiguousarray(thal_targets, np.int64)
        spk_t = np.zeros(record_cap, np.int64)
        spk_i = np.zeros(record_cap, np.int64)
        n, ev = _run(T, self.v, self.u, self.a, self.b, self.c, self.d, self.exc, self.I_next, self.I_ext,
                     self.out_ptr, self.syn_post, self.w, self.in_ptr, self.in_syn, self.syn_pre, self.plastic,
                     self.x_pre, self.y_post, self.elig, self.da, da,
                     p.mode, p.a_plus, p.a_minus, math.exp(-1 / p.tau_plus), math.exp(-1 / p.tau_minus),
                     math.exp(-1 / p.tau_c), math.exp(-1 / p.tau_d), p.da_tonic, p.w_max, p.stdp_lr,
                     thalamic, thal_amp, thal_targets, spk_t, spk_i, record_cap)
        m = min(n, record_cap)
        times, ids = spk_t[:m] + self.t, spk_i[:m]
        self.t += T
        self.spikes_total += n
        self.syn_events_total += ev
        return times, ids

    def energy(self) -> dict:
        """The biological energy bill: what a real brain pays ATP for."""
        sec = max(self.t, 1) / 1000
        return {"sim_seconds": sec, "spikes": self.spikes_total, "synaptic_events": self.syn_events_total,
                "rate_hz_per_neuron": self.spikes_total / sec / self.N}
