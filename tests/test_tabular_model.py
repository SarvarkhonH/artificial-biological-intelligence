"""baselines/tabular_model.py: plans over its own counts, breaks loops, runs in the maze. No torch."""

import numpy as np

from baselines.tabular_model import TabularModel
from benchmarks.learnability import make_world
from world.config import N_ACTIONS


def _agent(**kw):
    return TabularModel(make_world("maze", 900, "train").obs_layout, 0, **kw)


def test_plans_through_learned_chain():
    """States 0 -a1-> 1 -a2-> 2, reward only on (2, a3): value must flow back to state 0 along the chain."""
    ag = _agent(v_new=0.0, sweeps=50)
    for k in "abc":
        ag._id(k)
    for _ in range(3):
        for s in range(3):
            for a in range(N_ACTIONS):
                ag._learn(s, a, 0.0, s)                       # everything else is a self-loop without reward
        ag._learn(0, 1, 0.0, 1)
        ag._learn(1, 2, 0.0, 2)
        ag._learn(2, 3, 0.35, 0)
    ag._plan()
    assert [int(ag.Q[s].argmax()) for s in range(3)] == [1, 2, 3]
    assert ag.V[2] > ag.V[1] > ag.V[0] > 0


def test_untried_action_is_preferred_over_known_nothing():
    ag = _agent()
    ag._id("a")
    for a in range(N_ACTIONS - 1):
        ag._learn(0, a, 0.0, 0)
    ag._plan()
    assert int(ag.Q[0].argmax()) == N_ACTIONS - 1


def test_code_is_discrete_and_food_changes_it():
    w = make_world("maze", 900, "train")
    L, obs = w.obs_layout, w.observe()
    ag = TabularModel(L, 0)
    k = ag.code(obs)
    assert isinstance(k, tuple) and hash(k) is not None
    o2 = obs.copy()
    ty = o2[L.ray_type].reshape(L.n_rays, -1)
    ty[16] = 0
    ty[16, 6] = 1.0                                             # food on the middle ray
    o2[L.ray_dist][16] = 0.03
    assert ag.code(o2)[0] == "f" and ag.code(o2) != k


def test_short_life_in_maze_is_deterministic_and_uses_no_torch():
    def life():
        w = make_world("maze", 900, "train")
        ag, obs, acts = TabularModel(w.obs_layout, 900), w.observe(), []
        for _ in range(600):
            a = ag.act(obs)
            assert 0 <= a < N_ACTIONS
            acts.append(a)
            obs, _ = w.step(a)
        return acts, len(ag.ids)
    a1, n1 = life()
    a2, n2 = life()
    assert a1 == a2 and n1 == n2 and n1 > 5
    assert len(set(a1)) == N_ACTIONS                           # every action was tried
    import baselines.tabular_model as m
    assert "torch" not in open(m.__file__).read().split('"""', 2)[2]
