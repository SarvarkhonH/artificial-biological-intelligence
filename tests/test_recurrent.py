import numpy as np

from baselines.recurrent import Recurrent
from benchmarks.learnability import Reward, make_world
from world.config import N_ACTIONS


def _life(seed, steps, **over):
    w = make_world("maze", 909, "train")
    ag = Recurrent(w.obs_layout, seed, **over)
    obs, acts = w.observe(), []
    for _ in range(steps):
        acts.append(ag.act(obs))
        obs, _info = w.step(acts[-1])                # info is never passed to the creature
    return ag, acts


def test_acts_learns_and_is_reproducible():
    kw = dict(START=40, BURN=5, LEN=8, BATCH=4, EVERY=4)
    ag, acts = _life(0, 120, **kw)
    assert all(0 <= a < N_ACTIONS for a in acts)
    assert ag.n_updates == 20 and np.isfinite(ag.q_loss) and np.isfinite(ag.aux_loss)
    assert acts == _life(0, 120, **kw)[1]


def test_memory_changes_the_answer_to_the_same_look():
    """The same observation after two different pasts gives different Q values: the hidden state is used."""
    import torch
    w = make_world("maze", 909, "train")
    ag = Recurrent(w.obs_layout, 0, START=10**9)
    x = torch.rand(1, 6, ag.n_in)
    y = x.clone()
    y[:, :5] = torch.rand(1, 5, ag.n_in)             # a different past, the same present
    a = torch.zeros(1, 6, dtype=torch.long)
    h0 = torch.zeros(1, 1, ag.HIDDEN)
    with torch.no_grad():
        qx = ag.net["q"](ag._run(ag.net, x, a, h0)[0])[0, -1]
        qy = ag.net["q"](ag._run(ag.net, y, a, h0)[0])[0, -1]
    assert not torch.allclose(qx, qy)


def test_own_reward_matches_the_shared_formula():
    w = make_world("maze", 909, "train")
    L = w.obs_layout
    ag = Recurrent(L, 1, START=10**9)
    obs = w.observe()
    rew, rs = Reward("abi", obs, L), []
    for _ in range(300):
        obs, _info = w.step(ag.act(obs))
        rs.append(rew(obs, None))
    ag.act(obs)                                       # the reward of step t is written when step t + 1 is seen
    assert np.allclose(ag.R[:300], rs, atol=1e-6)
