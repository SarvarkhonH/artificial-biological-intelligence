"""Biological validation of the ABI substrate: it must reproduce what real neurons and synapses do."""
import numpy as np
import pytest

from abi.net import MODE_NONE, MODE_STDP, Network, Plasticity


def _spike_train(cell: str, current: float, ms: int = 1000) -> np.ndarray:
    net = Network([cell], plasticity=Plasticity(mode=MODE_NONE))
    net.I_ext[0] = current
    t, _ = net.run(ms)
    return t


def test_regular_spiking_adapts():
    """Izhikevich 2003 Fig. 2: RS cells fire tonically with spike-frequency adaptation (ISIs lengthen)."""
    isi = np.diff(_spike_train("RS", 10.0))
    assert len(isi) >= 5
    assert isi[0] < isi[-1]


def test_fast_spiking_is_fast_and_does_not_adapt():
    rs, fs = _spike_train("RS", 10.0), _spike_train("FS", 10.0)
    assert len(fs) > 2 * len(rs)
    isi = np.diff(fs)[3:]                                            # after the onset transient
    assert isi[-1] / isi[0] < 1.3


def test_intrinsically_bursting_starts_with_a_burst():
    isi = np.diff(_spike_train("IB", 10.0))
    assert isi[0] < 10 and isi[-1] > 2 * isi[0]


def test_chattering_fires_repeated_bursts():
    isi = np.diff(_spike_train("CH", 10.0))
    assert (isi < 10).sum() >= 5 and (isi > 20).sum() >= 3          # bimodal: within- and between-burst


def _stdp_dw(dt_ms: int, pairings: int = 30) -> float:
    """Pair a pre and a post spike dt ms apart (dt > 0: pre first), once per 300 ms; return the weight change."""
    net = Network(["RS", "RS"], plasticity=Plasticity(mode=MODE_STDP, stdp_lr=0.01, w_max=4.0))
    net.set_synapses(np.array([0]), np.array([1]), np.array([1.0]))
    w0 = net.w[0]
    pre_t, post_t = (50, 50 + dt_ms) if dt_ms >= 0 else (50 - dt_ms, 50)
    for _ in range(pairings):
        for t in range(300):
            net.I_ext[:] = 0.0
            if t == pre_t:
                net.I_ext[0] = 1000.0
            if t == post_t:
                net.I_ext[1] = 1000.0
            net.run(1)
    return float(net.w[0] - w0)


def test_stdp_window_matches_bi_and_poo():
    """Bi & Poo 1998: pre-before-post potentiates, post-before-pre depresses, both fade with |dt|."""
    dw = {dt: _stdp_dw(dt) for dt in (-40, -10, 10, 40)}
    assert dw[10] > 0 and dw[40] > 0
    assert dw[-10] < 0 and dw[-40] < 0
    assert abs(dw[10]) > abs(dw[40]) and abs(dw[-10]) > abs(dw[-40])


def test_random_cortex_fires_at_biological_rates():
    net = Network.random_cortex(seed=0, plasticity=Plasticity(mode=MODE_NONE))
    t, ids = net.run(2000, thalamic=1)
    rate = net.energy()["rate_hz_per_neuron"]
    assert 0.2 < rate < 20, rate                                    # cortex: ~0.1–10 Hz


def _reference_isi(cell: str, current: float, dt: float = 0.01, T: float = 1000.0) -> np.ndarray:
    from abi.net import CELL
    a, b, c, d = CELL[cell]
    v, u, sp = -65.0, b * -65.0, []
    for k in range(int(T / dt)):
        v += dt * (0.04 * v * v + 5 * v + 140 - u + current)
        u += dt * a * (b * v - u)
        if v >= 30:
            sp.append(k * dt)
            v, u = c, u + d
    return np.diff(sp)


@pytest.mark.parametrize("cell", ["RS", "FS", "LTS"])
def test_matches_fine_reference(cell):
    """Spike count and steady-state interval within 10% of a 0.01 ms reference integration."""
    ref = _reference_isi(cell, 10.0)
    got = np.diff(_spike_train(cell, 10.0))
    assert abs(len(got) - len(ref)) <= 0.1 * len(ref)
    assert abs(np.median(got[-5:]) - np.median(ref[-5:])) <= 0.1 * np.median(ref[-5:]) + 1.0
