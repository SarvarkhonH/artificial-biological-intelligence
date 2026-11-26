"""Checks demanded by research/PROTOCOL_FIX_F3.md."""
import sys

import numpy as np
import pytest

from abi import bridge, fix_f3
from abi.operant import Config
from common.seeding import stream


def _noise(seed, n):
    act = np.zeros(bridge.N_BUILT, bool)
    act[stream(seed, "bridge.noise_channels").choice(bridge.N_BUILT, n, replace=False)] = True
    return act, stream(seed, "bridge.noise")


@pytest.mark.parametrize("arm", ["external", "off"])
def test_no_mechanism_is_the_bridge_brain(arm):
    """mech=None: the same choices, dopamine and weights as abi/bridge.py at F3 n = 8, trial by trial."""
    a = bridge.Brain(Config(), 5, arm, n_extra=bridge.N_BUILT)
    b = fix_f3.Brain(Config(), 5, arm, n_extra=bridge.N_BUILT, mech=None)
    act, noise = _noise(5, 8)
    for cue in np.random.default_rng(0).integers(0, 2, 40):
        extra = (noise.random(bridge.N_BUILT) < 0.5) & act
        x, y = a.choose(int(cue), extra), b.choose(int(cue), extra)
        assert x == y
        assert a.outcome(x == cue) == b.outcome(y == cue)
    assert np.array_equal(a.net.w, b.net.w)


def test_c_is_identity_when_only_the_cue_is_lit():
    a = bridge.Brain(Config(), 6, "external", n_extra=bridge.N_BUILT)
    b = fix_f3.Brain(Config(), 6, "external", n_extra=bridge.N_BUILT, mech="C")
    off = np.zeros(bridge.N_BUILT, bool)
    for cue in np.random.default_rng(1).integers(0, 2, 30):
        x, y = a.choose(int(cue), off), b.choose(int(cue), off)
        assert x == y
        a.outcome(x == cue), b.outcome(y == cue)
    assert np.array_equal(a.net.w, b.net.w)


def test_c_scales_lit_channels():
    b = fix_f3.Brain(Config(), 6, "external", n_extra=bridge.N_BUILT, mech="C")
    on = np.zeros(bridge.N_BUILT, bool)
    on[[0, 1, 2, 3]] = True                                   # cue + 4 extra = 5 lit -> (1+1)/(1+5) = 1/3
    b.choose(0, on)
    lit = b.cue_of == 0
    assert np.allclose(b.net.I_ext[:b.nc][lit], b.gain[lit] / 3)


def test_b_gate_clears_eligibility_of_the_losing_pool():
    b = fix_f3.Brain(Config(), 7, "external", n_extra=bridge.N_BUILT, mech="B")
    act, noise = _noise(7, 8)
    for cue in (0, 1, 0, 1):
        a = b.choose(cue, (noise.random(bridge.N_BUILT) < 0.5) & act)
        e = b.net.elig[b._k]
        assert np.all(e[b._post_pool != a] == 0) and np.any(e[b._post_pool == a] != 0)
        b.outcome(a == cue)


def test_a_is_the_registered_rule():
    b = fix_f3.Brain(Config(), 8, "external", n_extra=bridge.N_BUILT, mech="A")
    k, post = b._k, b._post
    rng = np.random.default_rng(3)
    # 1) no clipping needed: every neuron's sum returns exactly to its value at birth
    b.net.w[k] = rng.uniform(1.0, 2.0, len(k))
    b._s0 = np.bincount(post, weights=rng.uniform(1.2, 1.8, len(k)), minlength=b.nm)
    b._normalise()
    assert np.allclose(np.bincount(post, weights=b.net.w[k], minlength=b.nm), b._s0)
    # 2) in general: one common shift per neuron, then the clip to [0, w_max]
    w = rng.uniform(0.0, 4.0, len(k))
    b.net.w[k] = w
    b._s0 = np.full(b.nm, 100.0)
    b._normalise()
    shift = (b._s0 - np.bincount(post, weights=w, minlength=b.nm)) / b._n_in
    assert np.allclose(b.net.w[k], np.clip(w + shift[post], 0.0, 4.0))
    # 3) plastic synapses only: the inhibitory wiring is untouched
    fixed = ~b.net.plastic
    before = b.net.w[fixed].copy()
    b._normalise()
    assert np.array_equal(b.net.w[fixed], before)


def test_registered_conditions_and_guard(monkeypatch):
    assert fix_f3.CONDITIONS[:4] == [("B", "F3_n8", "external"), ("A", "F3_n8", "external"),
                                     ("C", "F3_n8", "external"), ("C", "F3_n8", "off")]
    assert fix_f3.C_SIGMA == 1.0
    monkeypatch.setattr(sys, "argv", ["fix_f3", "--seeds", "3"])
    with pytest.raises(SystemExit):
        fix_f3.main()
