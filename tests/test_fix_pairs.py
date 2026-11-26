"""Checks demanded by research/PROTOCOL_FIX_F3_PAIRS.md."""
import sys

import numpy as np
import pytest

from abi import bridge, fix_f3, fix_pairs
from abi.operant import Config
from common.seeding import stream


def _noise(seed, n):
    act = np.zeros(bridge.N_BUILT, bool)
    act[stream(seed, "bridge.noise_channels").choice(bridge.N_BUILT, n, replace=False)] = True
    return act, stream(seed, "bridge.noise")


def _run(brain, seed, trials=40):
    act, noise = _noise(seed, 8)
    out = []
    for cue in np.random.default_rng(0).integers(0, 2, trials):
        a = brain.choose(int(cue), (noise.random(bridge.N_BUILT) < 0.5) & act)
        out.append((a, brain.outcome(a == cue)))
    return out


@pytest.mark.parametrize("mech", ["B", "A"])
def test_one_mechanism_is_fix_f3(mech):
    """A pair brain with one mechanism = fix_f3's brain with that mechanism, trial by trial."""
    a = fix_f3.Brain(Config(), 5, "external", n_extra=bridge.N_BUILT, mech=mech)
    b = fix_pairs.Brain(Config(), 5, "external", n_extra=bridge.N_BUILT, mechs=(mech,))
    assert _run(a, 5) == _run(b, 5)
    assert np.array_equal(a.net.w, b.net.w)


def test_no_mechanism_is_the_bridge_brain():
    a = bridge.Brain(Config(), 6, "external", n_extra=bridge.N_BUILT)
    b = fix_pairs.Brain(Config(), 6, "external", n_extra=bridge.N_BUILT, mechs=())
    assert _run(a, 6) == _run(b, 6)
    assert np.array_equal(a.net.w, b.net.w)


def test_pair_applies_both():
    b = fix_pairs.Brain(Config(), 7, "external", n_extra=bridge.N_BUILT, mechs=("B", "A"))
    act, noise = _noise(7, 8)
    calls = []
    orig = b._normalise
    b._normalise = lambda: (calls.append(1), orig())[1]
    for t, cue in enumerate((0, 1, 0, 1)):
        a = b.choose(cue, (noise.random(bridge.N_BUILT) < 0.5) & act)
        e = b.net.elig[b._k]
        assert np.all(e[b._post_pool != a] == 0) and np.any(e[b._post_pool == a] != 0)      # B
        b.outcome(a == cue)
        assert len(calls) == t + 1                                                            # A, every trial
    # the pair differs from either mechanism alone
    w = {m: fix_pairs.Brain(Config(), 7, "external", n_extra=bridge.N_BUILT, mechs=m) for m in [("B",), ("A",), ("B", "A")]}
    for br in w.values():
        _run(br, 7, 60)
    assert not np.array_equal(w[("B", "A")].net.w, w[("B",)].net.w)
    assert not np.array_equal(w[("B", "A")].net.w, w[("A",)].net.w)


def test_registered_conditions_and_guard(monkeypatch):
    assert fix_pairs.CONDITIONS == [("BA", "F3_n8", "external"), ("BA", "F3_n0", "external")]
    assert fix_pairs.PAIRS == {"BA": ("B", "A")}
    assert fix_pairs.NEXT == [("BA", "F3_n32", "external"), ("BA", "F3_n128", "external")]
    monkeypatch.setattr(sys, "argv", ["fix_pairs", "--seeds", "3"])
    with pytest.raises(SystemExit):
        fix_pairs.main()
