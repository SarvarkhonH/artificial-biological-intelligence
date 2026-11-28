"""Checks demanded by research/PROTOCOL_MAZE_SIGNAL.md (9d0cadb)."""
import numpy as np

from benchmarks import maze_signal as ms
from benchmarks import rung1


def test_c0_is_the_rung1_life():
    """C0 = benchmarks.rung1 life for the same arm (same draws), with the probes only reading."""
    for arm in ms.ARMS:
        a = rung1.life((arm, 104, 400, False, None))
        b = ms.life(("C0", arm, 104, 400))
        for tag in ("on", "off"):
            keys = ("faints", "food", "bumps", "hazard_steps")
            assert [{k: q[k] for k in keys} for q in a[tag]["quarters"]] == \
                   [{k: q[k] for k in keys} for q in b[tag]["quarters"]]
            assert a[tag]["random_faints"] == b[tag]["random_faints"]
            ra, rb = a[tag]["report"], b[tag]["report"]
            assert ra["actions"] == rb["actions"] and ra["w_mean"] == rb["w_mean"]


def test_conditions_change_one_factor():
    from abi.agent_ba import D3
    assert {c for c in ms.CONDITIONS if c.startswith("C")} == {f"C{i}" for i in range(8)}   # P*: H2 grid
    lay = __import__("world.env", fromlist=["World"]).World(ms.world_config("C0"), seed=1).obs_layout
    base = ms.make_agent("C0", "exd_intero", 5, lay)
    for c, field, val in (("C4", "da_pain", 0.0), ("C5", "da_food", 0.0), ("C6", "tau_c", 2000.0)):
        ag = ms.make_agent(c, "exd_intero", 5, lay)
        assert getattr(ag.cfg, field) == val
        diff = [f for f in D3.__dataclass_fields__ if getattr(ag.cfg, f) != getattr(base.cfg, f)]
        assert diff == [field]
        assert np.array_equal(ag.net.w, base.net.w)                       # same wiring at birth
    assert ms.make_agent("C6", "exd_intero", 5, lay).net.p.tau_c == 2000.0
    assert ms.world_config("C1").physics.bump_pain == 0.0 and ms.world_config("C0").physics.bump_pain == 0.1


def test_c3_adds_food_only():
    for tag in ("on", "off"):
        a, b = ms.layout("C0", 103, tag), ms.layout("C3", 103, tag)
        assert np.array_equal(a.grid, b.grid) and np.array_equal(a.hazard, b.hazard)
        assert len(a.food_cells) == 3 and len(b.food_cells) == 12
        assert np.array_equal(b.food_cells[:3], a.food_cells)
        extra = b.food_cells[3:]
        assert len({tuple(c) for c in b.food_cells.tolist()}) == 12
        assert all(a.grid[y, x] == 0 and not a.hazard[y, x] for x, y in extra)


def test_c2_drops_only_the_bump_dip():
    from world.env import World
    lay = World(ms.world_config("C0"), seed=1).obs_layout
    for cond, want in (("C0", -0.05), ("C2", 0.0)):
        ag = ms.make_agent(cond, "exd_intero", 5, lay)
        ag._dopamine(0.8, 0.0)                                            # sets the previous energy
        ag._info = {"bumped": True}
        assert np.isclose(ag._dopamine(0.8, 0.1), want)                   # bump: pain 0.1
        ag._info = {"bumped": True}
        assert np.isclose(ag._dopamine(0.8, float(np.float32(0.1))), want)   # as read from the float32 obs
        ag._info = {"hurt": True}
        assert np.isclose(ag._dopamine(0.8, 1.0), -0.5)                   # hazard still dips in both
        assert "hazard" in ag.raw_da


def test_c1_bump_is_felt_as_touch_not_pain():
    from world.config import FORWARD
    from world.env import World
    w = World(ms.world_config("C1"), seed=3)
    for _ in range(200):
        obs, info = w.step(FORWARD)
        if info["bumped"]:
            L = w.obs_layout
            assert obs[L.touch] == 1.0 and obs[L.pain] == 0.0
            return
    raise AssertionError("no bump in 200 forward steps")


def test_guard_and_summary():
    import sys
    import pytest
    sys.argv = ["maze_signal", "--conds", "C0", "--seeds", "3"]
    with pytest.raises(SystemExit):
        ms.main()
    r = ms.life(("C3", "exd_frozen", 101, 200))
    s = ms.summary(r)
    assert r["on"]["n_food_cells"] == 12 and len(s["on"]["E_q"]) == 4


def test_c2_gate_fires_in_a_real_life():
    """Deviation D1: the C2 gate must act on the observation the world really gives (float32)."""
    r = ms.life(("C2", "exd_intero", 101, 300))
    c0 = ms.life(("C0", "exd_intero", 101, 300))
    assert r["on"]["raw_da"].get("bump", [0, 0.0])[1] == 0.0 and r["on"]["raw_da"].get("bump", [0, 0])[0] == 0
    assert c0["on"]["raw_da"]["bump"][1] < 0
