import math

import numpy as np
import pytest

from world.config import (EAT, FORWARD, N_TYPES, STAY, T_FOOD, T_HAZARD, T_NONE, T_WALL, TURN_LEFT, WorldConfig)
from world.env import World
from world.generate import Layout, floor_cells, generate
from common.seeding import stream


def box(w=9, h=9) -> np.ndarray:
    g = np.zeros((h, w), dtype=np.int8)
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = 1
    return g


def empty_world(grid=None, food=(), hazards=(), **senses) -> World:
    grid = box() if grid is None else grid
    hz = np.zeros_like(grid, dtype=bool)
    for x, y in hazards:
        hz[y, x] = True
    cfg = WorldConfig()
    for k, v in senses.items():
        setattr(cfg.senses, k, v)
    lay = Layout(grid, hz, np.array(food, dtype=np.int64).reshape(-1, 2))
    return World(cfg, seed=1, layout=lay)


# ---------------------------------------------------------------- determinism
def test_same_seed_same_life():
    a, b = World(seed=7), World(seed=7)
    acts = stream(0, "test").integers(0, 5, 3000)
    for act in acts:
        oa, _ = a.step(act)
        ob, _ = b.step(act)
        assert np.array_equal(oa, ob)
    assert a.stats == b.stats


def test_different_seeds_different_worlds():
    assert not np.array_equal(World(seed=1).grid, World(seed=2).grid)


@pytest.mark.parametrize("kind", ["maze", "arena"])
def test_every_floor_cell_reachable(kind):
    for seed in range(5):
        lay = generate(WorldConfig(kind=kind, width=21, height=17), stream(seed, "layout"))
        g = lay.grid
        floor = {tuple(c) for c in floor_cells(g)}
        start = next(iter(floor))
        seen, todo = {start}, [start]
        while todo:
            x, y = todo.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n in floor and n not in seen:
                    seen.add(n)
                    todo.append(n)
        assert seen == floor


# ---------------------------------------------------------------- senses are correct
def test_ray_distance_to_wall():
    w = empty_world()
    w.place_agent(2.5, 4.5, 0.0)            # facing +x; wall cell x=8 begins at 8.0
    o = w.observe()
    L = w.obs_layout
    mid = w.cfg.senses.n_rays // 2          # 32 rays → no exact centre; both middle rays ~straight
    d = o[L.ray_dist][mid - 1:mid + 1] * w.cfg.senses.max_range
    assert np.all(np.abs(d - 5.5) < 0.05)
    types = o[L.ray_type].reshape(-1, N_TYPES)
    assert types[mid, T_WALL] == 1.0


def test_food_seen_and_occludes_wall():
    w = empty_world(food=[(6, 4)])
    w.place_agent(2.5, 4.5, 0.0)
    o = w.observe()
    types = o[w.obs_layout.ray_type].reshape(-1, N_TYPES)
    mid = w.cfg.senses.n_rays // 2
    assert types[mid, T_FOOD] == 1.0
    w.place_agent(2.5, 4.5, math.pi)        # turn around: food out of sight
    o = w.observe()
    types = o[w.obs_layout.ray_type].reshape(-1, N_TYPES)
    assert types[:, T_FOOD].sum() == 0


def test_food_behind_wall_is_hidden():
    g = box()
    g[2:7, 4] = 1                           # wall between agent and food
    w = empty_world(grid=g, food=[(6, 4)])
    w.place_agent(2.5, 4.5, 0.0)
    types = w.observe()[w.obs_layout.ray_type].reshape(-1, N_TYPES)
    assert types[:, T_FOOD].sum() == 0


def test_hazard_visible_and_hurts():
    w = empty_world(hazards=[(4, 4)])
    w.place_agent(2.5, 4.5, 0.0)
    types = w.observe()[w.obs_layout.ray_type].reshape(-1, N_TYPES)
    assert types[:, T_HAZARD].sum() > 0
    e0 = w.energy
    hurt = False
    for _ in range(8):
        o, info = w.step(FORWARD)
        hurt |= info["hurt"]
    assert hurt and w.stats["hazard_steps"] >= 1
    assert w.energy < e0 - 8 * w.cfg.physics.base_decay


def test_out_of_range_is_none():
    g = np.zeros((40, 40), dtype=np.int8)
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = 1
    w = empty_world(grid=g)
    w.place_agent(2.5, 20.5, 0.0)           # 37 cells of open floor ahead, range 10
    o = w.observe()
    mid = w.cfg.senses.n_rays // 2
    assert o[w.obs_layout.ray_dist][mid] == pytest.approx(1.0)
    assert o[w.obs_layout.ray_type].reshape(-1, N_TYPES)[mid, T_NONE] == 1.0


# ---------------------------------------------------------------- body
def test_bump_gives_touch_and_pain():
    w = empty_world()
    w.place_agent(7.5, 4.5, 0.0)            # wall right in front
    o, info = w.step(FORWARD)
    assert info["bumped"] and o[w.obs_layout.touch] == 1.0 and o[w.obs_layout.pain] > 0
    assert w.x == 7.5


def test_moving_costs_more_than_staying():
    a, b = empty_world(), empty_world()
    a.place_agent(2.5, 4.5, 0.0)
    b.place_agent(2.5, 4.5, 0.0)
    a.step(FORWARD)
    b.step(STAY)
    assert a.energy < b.energy


def test_eat_restores_and_food_respawns():
    w = empty_world(food=[(4, 4)])
    w.cfg.physics.respawn_delay = 5
    w.place_agent(4.5, 4.5, 0.0)
    w.energy = 0.5
    _, info = w.step(EAT)
    assert info["ate"] and w.energy > 0.8
    assert not w.food_active[0]
    _, info = w.step(EAT)
    assert not info["ate"]
    for _ in range(5):
        w.step(STAY)
    assert w.food_active[0]


def test_faint_respawns_but_life_continues():
    w = empty_world()
    w.energy = 0.0005
    _, info = w.step(STAY)
    assert info["fainted"] and w.stats["faints"] == 1
    assert w.energy == pytest.approx(w.cfg.physics.faint_energy)
    assert w.t == 1                          # same life, time keeps running
    assert w.observe()[w.obs_layout.pain] == 1.0   # fainting is felt as pain (no relief hack)


def test_efference_copy():
    w = empty_world()
    o, _ = w.step(TURN_LEFT)
    assert o[w.obs_layout.last_action][TURN_LEFT] == 1.0
    assert o[w.obs_layout.last_action].sum() == 1.0


# ---------------------------------------------------------------- NO privileged information (§2.4)
def _random_room(seed):
    """A room where, from the test poses, the agent sees walls, a landmark, food and a hazard."""
    rng = stream(seed, "room")
    g = box(13, 11)
    inner = rng.random((9, 11)) < 0.10
    g[1:-1, 1:-1][inner] = 1
    g[3:8, 2:9] = 0                          # keep the view open
    g[7, 12] = 3                             # a landmark on the far wall
    g[4, 12] = 2
    return g


ROOM_FOOD, ROOM_HAZ = [(8, 5)], [(6, 3)]
ROOM_POSES = [(3.37, 5.61, 0.0), (3.37, 5.61, math.pi / 6), (3.6, 5.3, 11 * math.pi / 6)]


def _assert_rich_view(w: World):
    """Guard against a vacuous test: the compared view must contain every kind of thing."""
    seen = set()
    for x, y, h in ROOM_POSES:
        w.place_agent(x, y, h)
        t = w.observe()[w.obs_layout.ray_type].reshape(-1, N_TYPES).sum(0)
        seen |= {i for i in range(N_TYPES) if t[i] > 0}
    assert {T_WALL, T_FOOD, T_HAZARD} <= seen and (seen & {2, 3, 4, 5}), seen


def test_observation_does_not_depend_on_absolute_position():
    """Same surroundings shifted by (dx, dy) cells → identical senses. No coordinates leak."""
    g = _random_room(0)
    food, haz = ROOM_FOOD, ROOM_HAZ
    a = empty_world(grid=g, food=food, hazards=haz, smell_noise=0.0)
    _assert_rich_view(a)
    dx, dy = 5, 3
    g2 = np.ones((g.shape[0] + dy + 2, g.shape[1] + dx + 4), dtype=np.int8)
    g2[dy:dy + g.shape[0], dx:dx + g.shape[1]] = g
    b = empty_world(grid=g2, food=[(x + dx, y + dy) for x, y in food],
                    hazards=[(x + dx, y + dy) for x, y in haz], smell_noise=0.0)
    for x, y, h in ROOM_POSES:
        a.place_agent(x, y, h)
        b.place_agent(x + dx, y + dy, h)
        assert np.allclose(a.observe(), b.observe(), atol=1e-5)


def test_observation_is_egocentric_under_rotation():
    """Rotate the whole world 90° and the agent with it → identical senses."""
    g = _random_room(1)
    H, W = g.shape
    food, haz = ROOM_FOOD, ROOM_HAZ
    a = empty_world(grid=g, food=food, hazards=haz, smell_noise=0.0)
    _assert_rich_view(a)
    g2 = np.ascontiguousarray(np.rot90(g))          # new[r, c] = old[c, W-1-r]
    rot = lambda x, y: (y, W - 1 - x)               # cell → cell
    b = empty_world(grid=g2, food=[rot(*c) for c in food], hazards=[rot(*c) for c in haz], smell_noise=0.0)
    for x, y, h in ROOM_POSES:
        a.place_agent(x, y, h)
        b.place_agent(y, W - x, h - math.pi / 2)    # continuous: (x, y) → (y, W - x)
        oa, ob = a.observe(), b.observe()
        assert np.allclose(oa, ob, atol=1e-4), np.nonzero(~np.isclose(oa, ob, atol=1e-4))


def test_observation_size_does_not_depend_on_world_size():
    small = World(WorldConfig(width=9, height=9), seed=0)
    big = World(WorldConfig(width=41, height=31), seed=0)
    assert small.observe().shape == big.observe().shape


def test_plain_walls_carry_no_position_signal():
    """D08: every non-landmark wall has the same type value, wherever it is."""
    lay = generate(WorldConfig(width=31, height=31, n_landmarks=0), stream(3, "layout"))
    assert set(np.unique(lay.grid)) == {0, 1}


# ---------------------------------------------------------------- interventions
def test_interventions_are_logged_and_work():
    w = empty_world(food=[(4, 4)])
    w.place_agent(2.5, 2.5, 0.0)
    w.set_cell(5, 5, 1)
    assert w.grid[5, 5] == 1
    w.move_food(0, 6, 6)
    assert (w.food_x[0], w.food_y[0]) == (6.5, 6.5)
    w.add_food(2, 6, visible=False)
    w.remove_food()
    assert len(w.food_x) == 0
    kinds = [e["kind"] for e in w.events]
    assert kinds == ["place_agent", "set_cell", "move_food", "add_food", "remove_food"]
    with pytest.raises(ValueError):
        w.set_cell(0, 3, 0)                  # border is permanent


def test_hidden_food_is_edible_but_invisible():
    w = empty_world()
    i = w.add_food(6, 4, visible=False)
    w.place_agent(2.5, 4.5, 0.0)
    types = w.observe()[w.obs_layout.ray_type].reshape(-1, N_TYPES)
    assert types[:, T_FOOD].sum() == 0
    w.place_agent(6.5, 4.5, 0.0)
    w.energy = 0.5
    _, info = w.step(EAT)
    assert info["ate"]


def test_swap_layout_keeps_body_state():
    w = World(seed=0)
    w.energy = 0.42
    old = w.grid.copy()
    w.swap_layout(seed=99)
    assert not np.array_equal(old, w.grid)
    assert w.energy == 0.42 and w.t == 0
