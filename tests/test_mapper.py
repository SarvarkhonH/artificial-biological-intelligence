import numpy as np

from abi.mapper import MapAgent, looks_here, rot
from benchmarks.learnability import make_world
from benchmarks.tolman0 import food_off, food_on


def test_rot_is_a_quarter_turn():
    assert rot((1, 0), 1) == (0, 1) and rot((1, 0), 2) == (-1, 0) and rot(rot((2, 3), 1), 3) == (2, 3)


def test_look_pattern_survives_quarter_turns_and_5_step_shifts():
    pts = [(i, j) for i in range(-7, 8) for j in range(-7, 8)]
    for q in range(4):
        assert all(looks_here(p) == looks_here((rot(p, q)[0] + 5, rot(p, q)[1] - 10)) for p in pts)


def test_no_food_mode_and_agent_uses_only_the_observation():
    w = make_world("maze", 999, "train")
    food_off(w)
    ag = MapAgent(w.obs_layout, 0)
    obs = w.observe()
    for _ in range(1500):
        obs, _info = w.step(ag.act(obs))            # info is never passed to the agent
    assert w.stats["food_eaten"] == 0 and ag.report()["places"] > 5
    food_on(w)
    assert w.food_active.all()


def test_path_integration_matches_the_world_within_one_life():
    w = make_world("maze", 998, "train")
    food_off(w)
    ag = MapAgent(w.obs_layout, 0)
    obs = w.observe()
    x0, y0 = w.x, w.y
    pts = []
    for _ in range(120):                             # shorter than a life: no faint yet
        a = ag.act(obs)                               # the agent has now taken in `obs` = the world as it is
        if ag.aligned:
            pts.append((ag.pos, w.x - x0, w.y - y0))
        obs, info = w.step(a)
        assert not info["fainted"]
    P, T = np.array([p[0] for p in pts], float) * 0.4, np.array([p[1:] for p in pts])
    err = min(np.abs(np.array([rot(tuple(p), q) for p in P]) - T).max() for q in range(4))
    assert err < 1e-6
