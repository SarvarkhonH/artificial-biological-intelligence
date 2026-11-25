"""Checks demanded by research/PROTOCOL_OPERANT.md."""
import sys

import numpy as np
import pytest

from abi import operant
from abi.operant import PHASES, Brain, Config


def test_phases_are_the_registered_ones():
    assert [(p[0], p[1]) for p in PHASES] == [("acq_A", 300), ("acq_B", 300), ("both", 200), ("reversal", 600)]
    assert operant.LAST == 50 and operant.PASS == 0.80


def test_no_cue_action_pair_is_wired_in():
    """Initial cue -> motor weights come from one distribution; cues and pools are wired identically."""
    c = Config()
    b = Brain(c, 11, "on")
    net = b.net
    k = np.flatnonzero(net.plastic)
    assert len(k) == b.nc * b.nm and np.all(net.syn_pre[k] < b.nc)
    w = net.w[k]
    mu, sd = w.mean(), w.std()
    cu, ac = b.cue_of[net.syn_pre[k]], b.pool[net.syn_post[k] - b.nc]
    for i in range(2):
        for j in range(2):
            x = w[(cu == i) & (ac == j)]
            assert len(x) == c.n_cue * c.n_motor
            assert abs(x.mean() - mu) < 5 * sd / np.sqrt(len(x))
    fixed = ~net.plastic
    assert np.all(net.syn_pre[fixed] >= b.nc)                 # no cue reaches the interneurons
    sig = set()
    for p in range(2):
        inh = b.nc + b.nm + p * c.n_inh + np.arange(c.n_inh)
        out = np.isin(net.syn_pre, inh)
        assert np.all(b.pool[net.syn_post[out] - b.nc] != p) and np.all(net.w[out] == -c.w_inh)
        sig.add((int(out.sum()), int(np.isin(net.syn_post, inh).sum())))
    assert len(sig) == 1


def test_off_arm_never_changes_weights_and_is_deterministic():
    b1, b2 = Brain(Config(), 5, "off"), Brain(Config(), 5, "off")
    w0 = b1.net.w.copy()
    for t in range(30):
        a1, a2 = b1.choose(t % 2), b2.choose(t % 2)
        assert a1 == a2
        b1.outcome(a1 == 0)
        b2.outcome(a2 == 0)
    assert np.array_equal(b1.net.w, w0)


def test_dopamine_of_the_on_arm_comes_from_the_body():
    c = Config(baseline_tau=0.0)
    b = Brain(c, 5, "on")
    b.energy = 0.5
    assert b.outcome(False) == 0.0                            # no food, no burst
    hungry = b.outcome(True)
    b.energy = 0.95
    sated = b.outcome(True)
    assert hungry > sated > 0                                 # the same food is worth less when sated
    e = Brain(c, 5, "external")
    assert e.outcome(True) == c.da_fixed and e.outcome(False) == 0.0


def test_evaluation_seeds_are_guarded(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["operant", "--seeds", "3"])
    with pytest.raises(SystemExit):
        operant.main()
    monkeypatch.setattr(sys, "argv", ["operant", "--seeds", "3", "--eval", "--set", "w_max=9"])
    with pytest.raises(SystemExit):
        operant.main()
