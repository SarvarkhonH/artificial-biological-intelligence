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


def test_move_grid_moves_cells_like_rot():
    from abi.mapper import GH, GN, move_grid
    V = np.zeros((6, GN, GN))
    V[2, 3 + GH, -1 + GH] = 1
    for q in range(4):
        x, y = rot((3, -1), q)
        W = move_grid(V, q, (2, -4))
        assert W.sum() == 1 and W[2, x + 2 + GH, y - 4 + GH] == 1


def test_register_recovers_a_known_turn_and_shift_and_refuses_a_tiny_overlap():
    from abi.mapper import GH, GN, move_grid, reg_ok, register
    rng = np.random.default_rng(0)
    V = np.zeros((6, GN, GN))
    cls = rng.choice(6, size=(13, 13), p=[0.5, 0.4, 0.025, 0.025, 0.025, 0.025])
    for i in range(13):
        for j in range(13):
            V[cls[i, j], i - 6 + GH, j - 6 + GH] = 3
    for q0, k0 in ((1, (3, -2)), (2, (-5, 1)), (3, (0, 4)), (0, (1, 1))):
        r = register(V, move_grid(V, q0, k0))             # B's cell c is A's cell rot(c - k0, -q0)
        k = rot((-k0[0], -k0[1]), -q0)
        assert (r["q"], r["k"]) == ((-q0) % 4, k) and r["conflict"] < 0.5 and reg_ok(r)
    small = np.zeros_like(V)
    small[:, GH:GH + 2, GH:GH + 2] = V[:, GH:GH + 2, GH:GH + 2]
    assert not reg_ok(register(V, small))


def test_cell_votes_agree_with_the_world_grid_within_one_life():
    from abi.mapper import cell_votes
    w = make_world("maze", 998, "train")
    food_off(w)
    ag = MapAgent(w.obs_layout, 0)
    obs = w.observe()
    x0, y0 = w.x, w.y                                    # answer key only; the creature never sees it
    for _ in range(120):
        obs, _info = w.step(ag.act(obs))
    assert len(ag.cur.pano) >= 2
    errs = []
    for q in range(4):
        bad = n = 0
        for node, pano in ag.cur.pano.items():
            cells, cls, on_line = cell_votes(pano, node)
            assert on_line > 0.9
            for c, k in zip(cells, cls):
                x, y = rot((int(c[0]), int(c[1])), q)
                g = int(w.grid[int(np.floor(y0 + y)), int(np.floor(x0 + x))])
                bad += int(g != (0 if k == 0 else k))
                n += 1
        errs.append(bad / n)
    assert min(errs) == 0.0 and n > 200
