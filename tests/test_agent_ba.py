"""Checks demanded by deviation D3 of research/PROTOCOL_RUNG1_WORLD.md."""
import numpy as np

from abi import agent_ba
from abi.agent import ABIAgent
from world.config import WorldConfig
from world.env import World


def _live(agent, seed=7, steps=60):
    w = World(WorldConfig(), seed=seed)
    obs, acts = w.observe(), []
    for _ in range(steps):
        a = agent.act(obs)
        acts.append(a)
        obs, _ = w.step(a)
    return acts


def _obs_layout():
    return World(WorldConfig(), seed=7).obs_layout


def test_d3_config_is_the_d4_full_run():
    c = agent_ba.D3
    assert (c.motor_bias, c.motor_sigma, c.motor_sigma_pool, c.w_inh, c.baseline_tau, c.a_minus, c.da_tonic,
            c.tau_c, c.w_max, c.w_init) == (1.5, 0.5, 5.0, 3.0, 500.0, 0.0, 0.0, 200.0, 6.0, 0.1)


def test_d4_arm_is_the_plain_agent_with_that_config():
    a = ABIAgent(_obs_layout(), 5, "abi_intero", agent_ba.D3)
    b = agent_ba.BAAgent(_obs_layout(), 5, "d4_intero")
    assert _live(a) == _live(b)
    assert np.array_equal(a.net.w, b.net.w)


def test_frozen_arm_never_changes_weights():
    b = agent_ba.BAAgent(_obs_layout(), 5, "ba_frozen")
    w0 = b.net.w.copy()
    _live(b)
    assert np.array_equal(b.net.w, w0)


def test_ba_applies_gate_and_normalisation_every_step():
    b = agent_ba.BAAgent(_obs_layout(), 5, "ba_intero")
    w = World(WorldConfig(), seed=7)
    obs = w.observe()
    for _ in range(40):
        a = b.act(obs)
        e = b.net.elig[b._k]
        assert np.all(e[b._post_pool != a] == 0)                                   # B
        s = np.bincount(b._post, weights=b.net.w[b._k], minlength=b.n_mot)
        wk = b.net.w[b._k]
        # A: the sum is restored exactly, except on a neuron where the clip held some weight at 0 or at w_max
        clipped = np.bincount(b._post, weights=((wk == 0) | (wk == b.cfg.w_max)), minlength=b.n_mot) > 0
        assert np.all((np.abs(b._s0 - s) < 1e-6) | clipped)
        obs, _ = w.step(a)
    plastic = b.net.plastic
    assert not np.array_equal(b.net.w[plastic], agent_ba.BAAgent(_obs_layout(), 5, "ba_frozen").net.w[plastic])


def test_ba_wiring_is_the_same_as_the_frozen_and_d4_arms():
    arms = [agent_ba.BAAgent(_obs_layout(), 9, a) for a in agent_ba.ARMS]
    for x in arms[1:]:
        for name in ("syn_pre", "syn_post", "w", "plastic"):
            assert np.array_equal(getattr(arms[0].net, name), getattr(x.net, name)), name


def test_d4_arms_follow_their_rule():
    from world.config import WorldConfig as WC
    w = World(WC(), seed=7)
    for name, (mode, k) in agent_ba.D4_ARMS.items():
        b = agent_ba.BAAgent(_obs_layout(), 5, name)
        assert np.allclose(b._target, k * b._s0)
        obs = World(WC(), seed=7).observe()
        b.act(obs)
        s = np.bincount(b._post, weights=b.net.w[b._k], minlength=b.n_mot)
        if mode == "fix":                                    # raised to k x birth after one step (no clip at 0)
            assert np.allclose(s, b._target, rtol=1e-3)
        else:                                                # ceil: below the target, A does nothing at birth
            assert np.all(s < b._target)
    # D3 arms keep k = 1, so the earlier result is reproducible
    assert np.array_equal(agent_ba.BAAgent(_obs_layout(), 5, "ba_intero")._target,
                          agent_ba.BAAgent(_obs_layout(), 5, "ba_intero")._s0)
