import numpy as np

from abi.cellmap import CellMapAgent
from abi.mapper import rot
from benchmarks.learnability import make_world
from benchmarks.tolman0 import food_off, food_on


def test_no_food_mode_and_agent_uses_only_the_observation():
    w = make_world("maze", 999, "train")
    food_off(w)
    ag = CellMapAgent(w.obs_layout, 0)
    obs = w.observe()
    for _ in range(1500):
        obs, _info = w.step(ag.act(obs))            # info is never passed to the agent
    assert w.stats["food_eaten"] == 0 and ag.report()["places"] > 5
    food_on(w)
    assert w.food_active.all()


def test_cell_from_path_integration_is_exact_within_one_life():
    w = make_world("maze", 998, "train")
    food_off(w)
    ag = CellMapAgent(w.obs_layout, 0)
    obs = w.observe()
    c0 = (int(w.x), int(w.y))
    pts = []
    for _ in range(300):                             # shorter than the first life: no faint yet
        a = ag.act(obs)                               # the agent has now taken in `obs` = the world as it is
        if ag.aligned:
            pts.append((ag.lcell(), (int(w.x) - c0[0], int(w.y) - c0[1])))
        obs, info = w.step(a)
        assert not info["fainted"]
    assert len({p[1] for p in pts}) > 5              # it did move through several cells
    assert any(all(rot(p, q) == t for p, t in pts) for q in range(4))


def test_links_learned_in_first_life_agree_with_the_grid():
    w = make_world("maze", 998, "train")
    food_off(w)
    ag = CellMapAgent(w.obs_layout, 0)
    obs = w.observe()
    c0 = (int(w.x), int(w.y))
    for _ in range(300):
        obs, _ = w.step(ag.act(obs))
    dirs = ((1, 0), (0, 1), (-1, 0), (0, -1))
    ok = []
    for q in range(4):
        good = n = 0
        for c, e in ag.G.edge.items():
            tc = (rot(c, q)[0] + c0[0], rot(c, q)[1] + c0[1])
            for d in range(4):
                if e[d]:
                    dd = rot(dirs[d], q)
                    inside = 0 <= tc[1] < 15 and 0 <= tc[0] < 15 and w.grid[tc[1], tc[0]] == 0
                    nb = w.grid[tc[1] + dd[1], tc[0] + dd[0]] == 0 if inside else False
                    n += 1
                    good += int(inside and (e[d] == 1) == bool(nb))
        ok.append((good, n))
    assert max(ok)[1] > 20 and any(g == n for g, n in ok) and ag.stats["contra"] == 0
