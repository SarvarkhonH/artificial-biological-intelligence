"""The benchmark harness: scenarios run, are deterministic, are solvable (oracle), and nothing privileged leaks."""
import ast
import json
from pathlib import Path

import numpy as np
import pytest

from baselines.random_agent import RandomAgent
from baselines.smell_reflex import SmellReflexAgent
from benchmarks.agents import factory, make_agent
from benchmarks.scenarios import (DETOUR_ENTRY, DETOUR_GOAL, DETOUR_START, SCENARIOS, bfs_dist, detour_layout,
                                  morris_layout, tmaze_layout)
from benchmarks.seeds import dev_seeds, make_hidden
from world.config import WorldConfig
from world.env import World

ROOT = Path(__file__).resolve().parents[1]


def _run(agent_name, test, seed=0):
    w = World(WorldConfig(), seed=100 + seed)
    a = make_agent(agent_name, 7 + seed, w.obs_layout, test)
    return SCENARIOS[test](a, world=w, seed=seed, quick=True, factory=factory(agent_name, w.obs_layout, test))


# ---------------------------------------------------------------- boundaries (D03, CLAUDE.md rule 5)
@pytest.mark.parametrize("pkg", ["abi", "baselines"])
def test_nothing_learning_imports_benchmarks_or_oracle(pkg):
    for f in (ROOT / pkg).glob("*.py"):
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""] + [a.name for a in node.names]
            else:
                continue
            for n in names:
                assert not n.startswith("benchmarks") and "oracle" not in n, f"{pkg}/{f.name} imports {n}"


def test_smell_reflex_reads_only_obs():
    tree = ast.parse((ROOT / "baselines" / "smell_reflex.py").read_text(encoding="utf-8"))
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not names & {"world", "info", "World"}
    assert not attrs & {"grid", "food_x", "food_y", "heading", "hazard", "stats", "x", "y"}


def test_oracle_file_is_marked_privileged():
    head = (ROOT / "benchmarks" / "oracle.py").read_text(encoding="utf-8")[:1500]
    assert "PRIVILEGED ORACLE" in head and "NEVER" in head


# ---------------------------------------------------------------- layouts are what the protocol claims
def test_detour_paths_have_the_tolman_honzik_ordering():
    g = detour_layout().grid.copy()
    g[g >= 2] = 1
    d = lambda grid: bfs_dist(grid, DETOUR_START)[DETOUR_GOAL[1], DETOUR_GOAL[0]]
    p1 = d(g)
    gA = g.copy(); gA[8, 8] = 1                                  # Block A: path 2 is the best detour
    gB = g.copy(); gB[3, 8] = 1                                  # Block B: only path 3 is left
    g23 = gA.copy(); g23[11, 9] = 1                              # paths 1 and 2 closed -> path 3 length
    assert p1 == 12 and d(gA) == 16 and d(gB) == 18 and d(g23) == 18
    assert set(DETOUR_ENTRY.values()) == {1, 2, 3}


def test_morris_and_tmaze_are_fully_connected():
    for lay in (morris_layout(), tmaze_layout()):
        g = (lay.grid != 0).astype(np.int8)
        ys, xs = np.nonzero(g == 0)
        d = bfs_dist(g, (xs[0], ys[0]))
        assert (d[g == 0] >= 0).all()


# ---------------------------------------------------------------- every scenario runs and reports
@pytest.mark.parametrize("test", sorted(SCENARIOS))
def test_scenario_quick_runs_and_reports(test):
    r = _run("random", test)
    assert r["test"] == test and isinstance(r["pass"], bool) and r["metrics"]
    json.dumps(r, default=float)                                   # serialisable raw record
    assert all(isinstance(v, float) for v in r["metrics"].values())


def test_scenarios_are_deterministic_by_seed():
    a, b = _run("smell", 2, seed=3), _run("smell", 2, seed=3)
    assert a["trials"] == b["trials"] and a["probe"] == b["probe"]
    c = _run("smell", 6, seed=3)
    d = _run("smell", 6, seed=3)
    assert [p["errors"] for p in c["phases"]] == [p["errors"] for p in d["phases"]]


# ---------------------------------------------------------------- solvability (D03): the oracle passes
@pytest.mark.parametrize("test", [1, 2, 3, 5, 6, 8])
def test_oracle_passes_quick(test):
    r = _run("oracle", test)
    assert r["pass"], (test, r["metrics"])


@pytest.mark.parametrize("test", [4, 7])
def test_oracle_reaches_criterion_where_contrast_needs_learning(test):
    r = _run("oracle", test)
    assert r["solvable"], r["metrics"]


def test_random_fails_survival_and_spatial_memory():
    assert not _run("random", 1)["pass"]
    assert not _run("random", 2)["pass"]


def test_hidden_food_cannot_be_seen():
    """Morris platform is invisible: no ray ever reports food while the agent stands next to it."""
    from benchmarks.scenarios import bait, enter, place, NORTH
    from world.config import T_FOOD
    w = World(WorldConfig(), seed=0)
    enter(w, morris_layout())
    bait(w, [(3, 3)], visible=False)
    place(w, (3, 5), NORTH)
    o = w.observe()
    assert o[w.obs_layout.ray_type].reshape(w.obs_layout.n_rays, -1)[:, T_FOOD].max() == 0


# ---------------------------------------------------------------- seeds (D07)
def test_hidden_seeds_written_once(tmp_path):
    p = tmp_path / "h.json"
    assert make_hidden(7, p) == 7
    s = json.loads(p.read_text())["seeds"]
    assert len(set(s)) == 7 and not set(s) & set(dev_seeds(5))
    with pytest.raises(FileExistsError):
        make_hidden(7, p)


def test_hidden_seed_file_is_gitignored():
    assert "benchmarks/.hidden_seeds.json" in (ROOT / ".gitignore").read_text()


def test_agents_obey_protocol():
    w = World(WorldConfig(), seed=0)
    o = w.observe()
    for a in (RandomAgent(0), SmellReflexAgent(w.obs_layout, 0)):
        assert 0 <= a.act(o) < 5
