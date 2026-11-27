"""Checks demanded by research/PROTOCOL_EXPAND.md."""
import numpy as np

from abi import expand
from abi.operant import Config


def _brain(arm="external", hc=None, seed=103):
    return expand.Brain(Config(), seed, arm, n_extra=0, hc=hc or expand.HConfig())


def test_wiring():
    b = _brain()
    net, hc = b.net, b.hc
    # fixed input: every H cell has exactly f distinct sensory inputs, none plastic
    fixed = (net.syn_pre < b.nc) & (net.syn_post >= b.h0) & (net.syn_post < b.m0)
    assert np.all(np.bincount(net.syn_post[fixed] - b.h0, minlength=b.nh) == hc.f)
    assert all(len(set(r)) == hc.f for r in b.src)
    assert not net.plastic[fixed].any()
    # no sensory -> motor synapse at all
    assert not ((net.syn_pre < b.nc) & (net.syn_post >= b.m0)).any()
    # plastic = H -> motor, all-to-all, one distribution below w_h_init
    assert net.plastic.sum() == b.nh * b.nm
    w = net.w[net.plastic]
    assert w.min() >= 0 and w.max() <= hc.w_h_init
    m = [w[b._post_pool == j].mean() for j in range(2)]
    assert abs(m[0] - m[1]) < 0.01 * hc.w_h_init * 10


def test_sparse_and_separating():
    """Kenyon-cell property (Dasgupta 2017; Litwin-Kumar 2017): a few % of cells per input, and the code of two
    inputs overlaps less than the inputs do (pattern separation)."""
    b = _brain("off")
    codes = {0: [], 1: []}
    for t in range(16):
        b.choose(t % 2)
        b.outcome(False)
        codes[t % 2].append(b.h_last.copy())
    frac = np.mean(b.h_active)
    assert 0.01 <= frac <= 0.08, frac
    A, B = (np.mean(codes[q], 0) > 0.5 for q in (0, 1))
    assert A.sum() > 10 and B.sum() > 10 and (A & B).sum() <= 0.1 * min(A.sum(), B.sum())


def test_mechanisms_and_off():
    b = _brain()
    s0 = b._s0.copy()
    for cue in (0, 1, 0, 1, 0, 1):
        a = b.choose(cue)
        e = b.net.elig[b._k]
        assert np.all(e[b._post_pool != a] == 0)                                   # B
        b.outcome(a == cue)
        s = np.bincount(b._post, weights=b.net.w[b._k], minlength=b.nm)
        assert np.allclose(s, s0, atol=1e-6) or (b.net.w[b._k] == 0).any()          # A
    off = _brain("off")
    w0 = off.net.w.copy()
    for cue in (0, 1, 0, 1):
        off.outcome(off.choose(cue) == cue)
    assert np.allclose(off.net.w, w0)


def test_maze_agent_builds():
    from world.config import WorldConfig
    from world.env import World
    world = World(WorldConfig(), seed=1)
    for arm in expand.MAZE_ARMS:
        ag = expand.ExpandAgent(world.obs_layout, 3, arm)
        net = ag.net
        ns, nm = ag.n_sens, ag.n_mot
        assert not ((net.syn_pre < ns) & (net.syn_post >= ns) & (net.syn_post < ns + nm)).any()
        assert net.plastic.sum() == ag.hc.n_h * nm
        obs = world.observe()
        for _ in range(5):
            obs, _ = world.step(ag.act(obs))
        r = ag.report()
        assert "h_active_per_step" in r


# ------------------------------------------------------------- research/PROTOCOL_EXPAND_DIRECT.md (72db1ba)
def _run(b, trials=12):
    out = []
    for t in range(trials):
        a = b.choose(t % 2)
        out.append((a, b.outcome(a == t % 2)))
    return out


def test_direct_false_is_the_frozen_expansion_brain():
    a = expand.Brain(Config(), 104, "external", hc=expand.HConfig())
    b = expand.Brain(Config(), 104, "external", hc=expand.HConfig(), direct=False)
    assert _run(a) == _run(b) and np.array_equal(a.net.w, b.net.w)


def test_direct_wiring_and_one_sum_per_motor_neuron():
    b = expand.Brain(Config(), 103, "external", hc=expand.HConfig(), direct=True)
    net = b.net
    d = (net.syn_pre < b.nc) & (net.syn_post >= b.m0) & (net.syn_post < b.m0 + b.nm)
    assert d.sum() == b.nc * b.nm and net.plastic[d].all()
    assert net.plastic.sum() == (b.nh + b.nc) * b.nm
    assert net.w[d].max() <= Config().w_init
    # direct weights are the bridge brain's draw
    from abi import bridge
    br = bridge.Brain(Config(), 103, "external")
    assert np.allclose(np.sort(net.w[d]), np.sort(br.net.w[br.net.plastic]))
    s0 = b._s0.copy()
    for cue in (0, 1, 0, 1, 0, 1):
        a = b.choose(cue)
        e = net.elig[b._k]
        assert np.all(e[b._post_pool != a] == 0)                                    # B on both pathways
        b.outcome(a == cue)
        s = np.bincount(b._post, weights=net.w[b._k], minlength=b.nm)
        assert np.allclose(s, s0, atol=1e-6) or (net.w[b._k] == 0).any()           # A: ONE sum, both pathways
    w = b.weights()
    assert 0 < w["direct_share"] < 1 and len(w["direct_cue"]) == 2
