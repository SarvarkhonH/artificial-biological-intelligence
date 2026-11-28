"""Checks demanded by research/PROTOCOL_INNATE_PRIOR.md (H2) and its deviation D1."""
import numpy as np
import pytest

from benchmarks import maze_signal as ms
from world.config import FORWARD, N_TYPES, T_FOOD, TURN_LEFT, TURN_RIGHT
from world.env import World

LAY = World(ms.world_config("C0"), seed=1).obs_layout


def test_prior_zero_is_c0():
    from abi.expand import ExpandAgent
    from abi.agent_ba import D3
    for arm in ms.ARMS:
        a = ms.make_agent("C0", arm, 7, LAY)
        b = ExpandAgent(LAY, 7, arm, cfg=D3, prior=0.0)
        assert np.array_equal(a.net.w, b.net.w) and np.array_equal(a._s0, b._s0)
        assert a.prior_mask is None and b.prior_mask is None


def test_prior_lands_only_on_food_to_taxis_pool():
    base = ms.make_agent("C0", "exd_intero", 7, LAY)
    ag = ms.make_agent("P1", "exd_intero", 7, LAY)
    net, ns, n = ag.net, ag.n_sens, LAY.n_rays
    changed = ag.net.w != base.net.w
    assert np.array_equal(changed, ag.prior_mask)
    assert np.allclose(ag.net.w[changed], base.net.w[changed] + 1.0)
    assert changed.sum() == n * ag.cfg.n_per * ag.cfg.n_motor          # each food channel -> one pool of 20
    pre, post = net.syn_pre[changed], net.syn_post[changed] - ns
    ray = (ag.chan[pre] - n) // N_TYPES
    assert np.all((ag.chan[pre] - n) % N_TYPES == T_FOOD) and np.all(pre < ns)
    want = np.where(ray < 15.5 - 1.5, TURN_LEFT, np.where(ray > 15.5 + 1.5, TURN_RIGHT, FORWARD))
    assert np.array_equal(ag.pool[post], want)
    assert set(want.tolist()) == {TURN_LEFT, TURN_RIGHT, FORWARD}
    assert np.all(net.plastic[changed])                                 # the prior may be unlearned
    assert np.all(ag._s0 >= base._s0) and ag._s0.sum() > base._s0.sum()  # A's birth sum includes it
    big = ms.make_agent("P6", "exd_intero", 7, LAY)
    assert big.net.w[big.prior_mask].max() <= big.cfg.w_max == 6.0 and big.net.w[big.prior_mask].min() >= 6.0


def test_frozen_weights_stay_and_probe_runs():
    r = ms.life(("P3", "exd_frozen", 101, 2000))   # seed 101 sees food within 2000 steps
    assert r["on"]["report"]["prior_w_ratio"] == 1.0 and r["off"]["report"]["prior_w_ratio"] == 1.0
    s = ms.summary(r)
    assert 0.0 <= s["on"]["dominance"] <= 1.0
    assert sum(q["vis_steps"] for q in r["on"]["quarters"]) > 0


def test_prior_needs_the_direct_path():
    from abi.expand import ExpandAgent
    with pytest.raises(ValueError):
        ExpandAgent(LAY, 7, "ex_intero", prior=1.0)
