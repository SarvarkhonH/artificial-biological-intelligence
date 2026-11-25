"""Checks demanded by research/PROTOCOL_BRIDGE.md (with amendment A1)."""
import sys

import numpy as np
import pytest

from abi import bridge, operant
from abi.bridge import CONDITIONS, Brain
from abi.operant import Config


def test_level_zero_is_the_frozen_operant_brain():
    """No extra channels, m = 2: the same choices, dopamine and weights as abi/operant.py, trial by trial."""
    for arm in ("external", "on", "off"):
        a, b = operant.Brain(Config(), 7, arm), Brain(Config(), 7, arm)
        cues = np.random.default_rng(0).integers(0, 2, 60)
        for cue in cues:
            x, y = a.choose(int(cue)), b.choose(int(cue))
            assert x == y
            assert a.outcome(x == cue) == b.outcome(y == cue)
        assert np.array_equal(a.net.w, b.net.w)


def test_levels_are_the_registered_ones():
    assert list(CONDITIONS) == ["base", "F1_p0.5", "F1_p0.2", "F1_p0.05", "F2a_j1", "F2a_j2", "F2a_j5",
                                "F2b_k2", "F2b_k3", "F2b_k5", "F3_n0", "F3_n8", "F3_n32", "F3_n128", "F4_m5"]
    assert [(p[0], p[1]) for p in bridge.PHASES] == [("learn", 1000), ("reversal", 1000)]
    assert bridge.LAST == 100 and bridge.FINAL == 50 and bridge.PASS == 0.80 and bridge.N_BUILT == 128


@pytest.mark.parametrize("n,m", [(8, 2), (0, 5)])
def test_extra_channels_and_pools_are_wired_like_the_others(n, m):
    c = Config()
    b = Brain(c, 11, "external", n_extra=n, m=m)
    net = b.net
    k = np.flatnonzero(net.plastic)
    assert len(k) == b.nc * b.nm and np.all(net.syn_pre[k] < b.nc)
    w = net.w[k]
    mu, sd = w.mean(), w.std()
    cu, ac = b.cue_of[net.syn_pre[k]], b.pool[net.syn_post[k] - b.nc]
    for i in range(2 + n):
        for j in range(m):
            x = w[(cu == i) & (ac == j)]
            assert len(x) == c.n_cue * c.n_motor and abs(x.mean() - mu) < 5 * sd / np.sqrt(len(x))
    sig = set()
    for p in range(m):
        inh = b.nc + b.nm + p * c.n_inh + np.arange(c.n_inh)
        out = np.isin(net.syn_pre, inh)
        assert p not in b.pool[net.syn_post[out] - b.nc] and np.all(net.w[out] == -c.w_inh)
        sig.add((int(out.sum()), int(np.isin(net.syn_post, inh).sum())))
    assert len(sig) == 1
    if n:                                                     # only the extra channels that are on get input
        on = np.zeros(n, bool)
        on[[1, 4]] = True
        b.choose(0, on)
        I, lit = net.I_ext[:b.nc], np.isin(b.cue_of, [0, 3, 6])
        assert np.all(I[lit] > 0) and np.all(I[~lit] == 0)


def test_f2a_delay_is_exact_and_rewards_do_not_mix():
    """Check 1: each reward arrives exactly j trials after the choice that earned it, in order, none lost."""
    rng = np.random.default_rng(1)
    oks = rng.random(400) < 0.6
    for j in (0, 1, 2, 5):
        for p in (1.0, 0.5):
            ref = bridge.RewardRule(np.random.default_rng(9), p=p)
            earned = [ref.step(bool(o)) for o in oks]                 # j = 0: delivered = earned
            late = bridge.RewardRule(np.random.default_rng(9), p=p, j=j)
            got = [late.step(bool(o)) for o in oks]
            assert got == [False] * j + earned[:len(oks) - j]
    chain = bridge.RewardRule(np.random.default_rng(0), k=3)
    seq = [True, True, False, True, True, True, True, True, True]
    assert [chain.step(s) for s in seq] == [False, False, False, False, False, True, False, False, True]


def test_f2a_delay_in_brain_milliseconds():
    """The delay in simulated brain time: end of the choice window -> dopamine = j x (cue_ms + iti_ms)."""
    c = Config()
    b = Brain(c, 4, "external")
    rule = bridge.RewardRule(np.random.default_rng(0), j=2)
    chose_at, given_at = [], []
    for t in range(12):
        b.choose(0)
        chose_at.append(b.net.t)                     # end of the choice window
        fed = rule.step(t == 3)                      # only trial 3 earns a reward
        if fed:
            given_at.append(b.net.t)                 # dopamine is the first ms of this pause
        b.outcome(fed)
    assert given_at == [chose_at[3] + 2 * (c.cue_ms + c.iti_ms)]
    assert c.cue_ms + c.iti_ms == 350                # j = 1, 2, 5 -> 350, 700, 1750 ms exactly


def test_f3_levels_differ_only_in_the_noise_channels():
    """Check 2: at every F3 level the same neurons, synapses, weights and constants; only active channels differ."""
    built = [Brain(Config(), 3, "external", n_extra=bridge.N_BUILT) for _ in range(2)]
    a, b = built
    assert a.net.N == 2 * 40 + 128 * 40 + 2 * 20 + 2 * 5
    for name in ("syn_pre", "syn_post", "w", "plastic", "a", "b", "c", "d"):
        assert np.array_equal(getattr(a.net, name), getattr(b.net, name)), name
    assert np.array_equal(a.gain, b.gain) and a.cfg == b.cfg == Config()
    for cond in ("F3_n0", "F3_n8", "F3_n32", "F3_n128"):
        assert CONDITIONS[cond]["f3"] and set(CONDITIONS[cond]) == {"n", "f3"}
    # noise: channel choice per seed, on with probability 0.5, nothing else lit
    from common.seeding import stream
    act = np.zeros(bridge.N_BUILT, bool)
    act[stream(3, "bridge.noise_channels").choice(bridge.N_BUILT, 32, replace=False)] = True
    noise = stream(3, "bridge.noise")
    frac = np.mean([((noise.random(bridge.N_BUILT) < 0.5) & act)[act].mean() for _ in range(400)])
    assert 0.45 < frac < 0.55


def test_reward_rules_and_bookkeeping():
    base = bridge.life((100, "off", "base"))["phases"]["learn"]
    assert base["rewards"] == base["n_correct"] and 400 < base["n_correct"] < 600     # chance; every correct fed
    assert base["trials"] == 1000 and len(base["curve"]) == 20
    rare = bridge.life((100, "off", "F1_p0.05"))["phases"]["learn"]
    assert rare["n_correct"] == base["n_correct"] and rare["rewards"] < 0.1 * rare["n_correct"]
    late = bridge.life((100, "off", "F2a_j5"))["phases"]["learn"]
    assert late["n_correct"] == base["n_correct"]                 # plasticity off: identical choices
    assert base["rewards"] - 5 <= late["rewards"] <= base["rewards"]   # same rewards, the last <= 5 still pending
    chain = bridge.life((100, "off", "F2b_k5"))["phases"]["learn"]
    assert chain["rewards"] < 40
    f3 = bridge.life((100, "off", "F3_n8"))
    assert len(f3["noise_channels"]) == 8
    five = bridge.life((100, "off", "F4_m5"))["phases"]["learn"]
    assert 100 < five["n_correct"] < 300                          # chance 0.20


def test_evaluation_seeds_are_guarded(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["bridge", "--seeds", "3"])
    with pytest.raises(SystemExit):
        bridge.main()
