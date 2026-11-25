"""Checks demanded by research/PROTOCOL_RUNG1_WORLD.md before any ABI arm is evaluated."""
import numpy as np
import pytest

from abi.agent import ABIAgent, Config
from benchmarks.rung1 import life, rates
from benchmarks.agents import factory, make_agent
from benchmarks.scenarios import survival
from common.seeding import stream
from world.config import N_ACTIONS, N_TYPES, WorldConfig
from world.env import World


def _world(seed=7):
    return World(WorldConfig(), seed=seed)


@pytest.mark.parametrize("arm", ["random", "smell"])
def test_runner_reproduces_repository_survival(arm):
    """The quarter runner must give exactly the numbers of benchmarks/scenarios.py::survival."""
    seed, steps = 3, 2000
    world = World(WorldConfig(), seed=int(stream(seed, "bench.world.1").integers(0, 2**31 - 1)))
    agent = make_agent(arm, int(stream(seed, "bench.agent.1").integers(0, 2**31 - 1)), world.obs_layout, 1)
    ref = survival(agent, world=world, seed=seed, quick=True, factory=factory(arm, world.obs_layout, 1))
    mine = life((arm, seed, steps, False, None))
    for tag in ("on", "off"):
        for k in ("faints", "food", "random_faints", "random_food"):
            assert mine[tag][k] == ref["raw"][tag][k], (tag, k)
    m = rates(mine)
    assert m["faints_per_1k_on"] == ref["metrics"]["faints_per_1k_on"]
    assert sum(q["faints"] for q in mine["on"]["quarters"]) == mine["on"]["faints"]


def test_no_reflex_in_initial_weights():
    """Initial sensory->motor weights: one distribution for every ray direction, object type, sense and action."""
    w = _world()
    a = ABIAgent(w.obs_layout, seed=11)
    net, n_rays = a.net, w.obs_layout.n_rays
    assert np.all(net.syn_pre < a.n_sens) and np.all(net.syn_post >= a.n_sens)      # sensory -> motor only
    assert len(net.w) == a.n_sens * a.n_mot                                         # all-to-all, no gaps
    assert net.plastic.all()
    chan = a.chan[net.syn_pre]
    pool = a.pool[net.syn_post - a.n_sens]
    mu, sd = net.w.mean(), net.w.std()
    assert abs(mu - a.cfg.w_init / 2) < 0.001

    def check(groups, name):
        for g in np.unique(groups[groups >= 0]):
            x = net.w[groups == g]
            assert abs(x.mean() - mu) < 5 * sd / np.sqrt(len(x)), (name, g)
            assert abs(x.std() - sd) < 0.1 * sd, (name, g)

    is_type = (chan >= n_rays) & (chan < n_rays * (1 + N_TYPES))
    ray = np.where(chan < n_rays, chan, np.where(is_type, (chan - n_rays) // N_TYPES, -1))
    typ = np.where(is_type, (chan - n_rays) % N_TYPES, -1)
    side = np.where(ray < 0, -1, (ray >= n_rays // 2).astype(int))                  # left half / right half
    check(ray, "ray direction")
    check(typ, "object type")
    check(pool, "action")
    for p in range(N_ACTIONS):                                                      # e.g. "food on the left -> turn left"
        sel = pool == p
        check(np.where(sel, side, -1), f"side x action {p}")
        check(np.where(sel, typ, -1), f"type x action {p}")


def test_agent_reads_observation_only_and_is_deterministic():
    w1, w2 = _world(), _world()
    a1, a2 = ABIAgent(w1.obs_layout, 5), ABIAgent(w2.obs_layout, 5)
    assert not hasattr(a1, "bind")
    o1, o2 = w1.observe(), w2.observe()
    acts = []
    for _ in range(60):
        x, y = a1.act(o1), a2.act(o2)
        assert x == y
        acts.append(x)
        o1, _ = w1.step(x)
        o2, _ = w2.step(y)
    assert len(set(acts)) > 1


def test_frozen_arm_never_changes_weights():
    w = _world()
    a = ABIAgent(w.obs_layout, 5, "abi_frozen")
    w0 = a.net.w.copy()
    obs = w.observe()
    for _ in range(100):
        obs, _ = w.step(a.act(obs))
    assert np.array_equal(a.net.w, w0)


def test_dopamine_comes_from_interoception_only():
    w = _world()
    a = ABIAgent(w.obs_layout, 5, "abi_intero")
    c = Config()
    assert a._dopamine(0.5, 0.0) == 0.0                         # first observation: nothing to compare
    assert a._dopamine(0.499, 0.0) == 0.0                       # ordinary decay
    assert a._dopamine(0.849, 0.0) == pytest.approx(c.da_food * 0.35 * 0.501)   # fed while half hungry
    assert a._dopamine(0.848, 0.1) == pytest.approx(-c.da_pain * 0.1)           # bump
    a._prev_energy = 0.001
    assert a._dopamine(0.3, 1.0) < 0                            # waking from a faint is not a reward
    e = ABIAgent(w.obs_layout, 5, "abi_external")
    e._dopamine(0.9, 0.0)
    full = e._dopamine(0.99, 0.0)
    e._prev_energy = 0.2
    assert e._dopamine(0.55, 0.0) == full == c.da_fixed_burst   # same burst, hungry or not


def test_evaluation_seeds_are_guarded(monkeypatch):
    import sys

    from benchmarks import rung1
    monkeypatch.setattr(sys, "argv", ["rung1", "--arms", "abi_intero", "--seeds", "3"])
    with pytest.raises(SystemExit):
        rung1.main()


def test_lateral_inhibition_is_symmetric_and_fixed():
    """Deviation D1: the same inhibitory wiring for every pool, never plastic, no sensory input to interneurons."""
    w = _world()
    c = Config(w_inh=3.0)
    a = ABIAgent(w.obs_layout, 11, "abi_intero", c)
    net, ns, nm = a.net, a.n_sens, a.n_mot
    assert a.n_inh == N_ACTIONS * c.n_inh
    plastic = net.plastic
    assert np.all(net.syn_pre[plastic] < ns) and plastic.sum() == ns * nm
    fixed = ~plastic
    assert np.all(net.syn_pre[fixed] >= ns)                       # nothing sensory reaches the interneurons
    sig = []
    for p in range(N_ACTIONS):
        mot = ns + np.flatnonzero(a.pool == p)
        inh = ns + nm + p * c.n_inh + np.arange(c.n_inh)
        exc = np.isin(net.syn_pre, mot) & fixed
        assert np.all(np.isin(net.syn_post[exc], inh)) and np.all(net.w[exc] == c.w_mi)
        out = np.isin(net.syn_pre, inh)
        tgt_pool = a.pool[net.syn_post[out] - ns]
        assert p not in tgt_pool and np.all(net.w[out] == -c.w_inh)
        sig.append((int(exc.sum()), int(out.sum()), tuple(np.bincount(tgt_pool, minlength=N_ACTIONS)[np.arange(N_ACTIONS) != p])))
    assert len(set(sig)) == 1                                     # identical for all five pools
    fixed_w = net.w[fixed].copy()
    obs = w.observe()
    for _ in range(50):
        obs, _ = w.step(a.act(obs))
    assert np.array_equal(net.w[fixed], fixed_w)
    off = ABIAgent(w.obs_layout, 11, "abi_intero_noinh", c)
    assert off.n_inh == 0 and len(off.net.w) == ns * nm


def test_reward_baseline_removes_a_constant_signal():
    """Deviation D2: dopamine is the interoceptive signal minus its running average, from energy and pain only."""
    w = _world()
    a = ABIAgent(w.obs_layout, 5, "abi_intero", Config(baseline_tau=10.0))
    obs = w.observe()
    obs[w.obs_layout.pain] = 0.2                      # the same mild pain on every step
    for _ in range(80):
        a.act(obs)
    assert abs(a._baseline + a.cfg.da_pain * 0.2) < 1e-3          # baseline has converged to the constant dip
    before = a.da_neg
    a.act(obs)
    assert abs(a.da_neg - before) < 1e-3                          # so the dip no longer reaches the synapses
