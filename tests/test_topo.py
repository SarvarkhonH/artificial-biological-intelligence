"""baselines.topo.Topo: what it learns by itself in a short life (debug seed 900). Runs in seconds."""
import inspect

from baselines import topo
from baselines.topo import Topo
from benchmarks.learnability import make_world


def live(seed, steps):
    w = make_world("maze", seed, "train")
    ag, obs = Topo(w.obs_layout, seed), w.observe()
    for _ in range(steps):
        obs, _ = w.step(ag.act(obs))
    return w, ag


def test_learns_its_own_turn_and_places():
    w, ag = live(900, 1500)
    r = ag.report()
    assert r["K"] == 12                      # found by itself: 12 right turns bring the view back
    assert r["left_undoes_right"]
    assert r["places"] >= 20 and r["links"] >= 15


def test_no_geometry_in_the_source():
    src = inspect.getsource(topo)
    for word in ("math.pi", "STEP", "step_size", "turn_angle", "cos(", "sin(", "info[", "abi.mapper"):
        assert word not in src


def test_same_seed_same_life():
    a, b = live(900, 600), live(900, 600)
    assert a[0].stats == b[0].stats and a[1].report() == b[1].report()


def test_finds_and_returns_to_food():
    w, ag = live(900, 6000)
    assert ag.report()["food_places"] >= 1
    assert w.stats["food_eaten"] >= 8        # random eats about 3-4 per 5 000 steps
