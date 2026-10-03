"""World v2 (MuJoCo) tests: same contract as v1 (tests/test_world.py), plus physics that is real.

The privileged-information tests from v1 are reproduced on EVERY sense, the camera included: shift the world by
whole cells or rotate it by 90° (with the rat) and the observation must not change.
"""
import math

import numpy as np
import pytest

from common.seeding import stream
from world.config import EAT, FORWARD, N_TYPES, STAY, T_FOOD, T_HAZARD, T_NONE, T_WALL, TURN_LEFT, TURN_RIGHT, WorldConfig
from world.env import ObsLayout, World
from world.generate import Layout
from world3d import ObsLayout3D, Senses3D, World3D, World3DConfig

mujoco = pytest.importorskip("mujoco")


def box(w=9, h=9) -> np.ndarray:
    g = np.zeros((h, w), dtype=np.int8)
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = 1
    return g


def world3d(grid=None, food=(), hazards=(), mode="full", backend="auto", **senses) -> World3D:
    grid = box() if grid is None else grid
    hz = np.zeros_like(grid, dtype=bool)
    for x, y in hazards:
        hz[y, x] = True
    cfg = World3DConfig()
    cfg.senses3d.obs_mode = mode
    cfg.senses3d.camera_backend = backend
    for k, v in senses.items():
        setattr(cfg.senses, k, v)
    lay = Layout(grid, hz, np.array(food, dtype=np.int64).reshape(-1, 2))
    return World3D(cfg, seed=1, layout=lay)


def eye_x_cells(w: World3D) -> float:
    return w.cfg.body.eye_x / w.cfg.body.cell_size


def green(img) -> np.ndarray:
    """Food-coloured pixels. The eye is 32×16 with anti-aliasing, so a mound a few cells away is 1-2 blended
    pixels (measured: RGB 96,120,102 at 3.5 cells); hence a soft criterion."""
    img = img.astype(int)
    return img[..., 1] > np.maximum(img[..., 0], img[..., 2]) + 15


def orange(img) -> np.ndarray:
    img = img.astype(int)
    return (img[..., 0] > img[..., 1] + 60) & (img[..., 0] > img[..., 2] + 80)


# ---------------------------------------------------------------- determinism and the shared layout
def test_same_seed_same_life_full_senses():
    a, b = World3D(seed=7), World3D(seed=7)
    acts = stream(0, "test").integers(0, 5, 300)
    for act in acts:
        oa, _ = a.step(act)
        ob, _ = b.step(act)
        assert np.array_equal(oa, ob)
    assert a.stats == b.stats and a.energy == b.energy
    assert np.array_equal(a.data.qpos, b.data.qpos)


def test_different_seeds_different_worlds():
    assert not np.array_equal(World3D(seed=1).grid, World3D(seed=2).grid)


@pytest.mark.parametrize("kind", ["maze", "arena"])
def test_same_layouts_and_birth_pose_as_v1(kind):
    for seed in range(3):
        cfg = WorldConfig(kind=kind, width=17, height=13)
        v1, v2 = World(cfg, seed=seed), World3D(cfg, seed=seed)
        assert np.array_equal(v1.grid, v2.grid) and np.array_equal(v1.hazard, v2.hazard)
        assert np.array_equal(v1.food_x, v2.food_x) and np.array_equal(v1.food_y, v2.food_y)
        assert (v1.x, v1.y) == pytest.approx((v2.x, v2.y), abs=1e-9)
        assert v1.heading == pytest.approx(v2.heading, abs=1e-9)


# ---------------------------------------------------------------- senses are correct
def test_ray_distance_to_wall_from_the_eye():
    w = world3d(mode="v1")
    w.place_agent(2.5, 4.5, 0.0)            # facing +x; wall cell x=8 begins at 8.0; the eye is ahead of the axle
    o = w.observe()
    L = w.obs_layout
    mid = w.cfg.senses.n_rays // 2
    d = o[L.ray_dist][mid - 1:mid + 1] * w.cfg.senses.max_range
    assert np.all(np.abs(d - (8.0 - 2.5 - eye_x_cells(w))) < 0.02), d
    assert o[L.ray_type].reshape(-1, N_TYPES)[mid, T_WALL] == 1.0


def test_food_seen_by_rays_and_camera_and_occludes_wall():
    w = world3d(food=[(6, 4)])
    w.place_agent(2.5, 4.5, 0.0)
    L = w.obs_layout
    o = w.observe()
    types = o[L.ray_type].reshape(-1, N_TYPES)
    mid = w.cfg.senses.n_rays // 2
    assert types[mid, T_FOOD] == 1.0
    img = w.camera_image()
    assert green(img)[:, 12:20].sum() >= 1                         # the mound, 3.2 cells ahead, mid-image
    w.place_agent(4.0, 4.5, 0.0)
    near = w.camera_image()
    assert green(near)[:, 12:20].sum() >= 4 and green(near)[:, :8].sum() == 0
    w.place_agent(2.5, 4.5, math.pi)                                # turn around: food out of sight
    o = w.observe()
    assert o[L.ray_type].reshape(-1, N_TYPES)[:, T_FOOD].sum() == 0
    assert green(w.camera_image()).sum() == 0


def test_food_behind_wall_is_hidden():
    g = box()
    g[2:7, 4] = 1
    w = world3d(grid=g, food=[(6, 4)])
    w.place_agent(2.5, 4.5, 0.0)
    assert w.observe()[w.obs_layout.ray_type].reshape(-1, N_TYPES)[:, T_FOOD].sum() == 0
    assert green(w.camera_image()).sum() == 0


def test_hazard_visible_and_hurts():
    w = world3d(hazards=[(4, 4)], mode="v1")
    w.place_agent(2.5, 4.5, 0.0)
    assert w.observe()[w.obs_layout.ray_type].reshape(-1, N_TYPES)[:, T_HAZARD].sum() > 0
    w.camera_backend = "gl"
    assert orange(w.camera_image()).sum() > 0
    e0 = w.energy
    hurt = False
    for _ in range(8):
        _, info = w.step(FORWARD)
        hurt |= info["hurt"]
    assert hurt and w.stats["hazard_steps"] >= 1
    assert w.energy < e0 - 8 * w.cfg.physics.base_decay


def test_out_of_range_is_none():
    g = np.zeros((40, 40), dtype=np.int8)
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = 1
    w = world3d(grid=g, mode="v1")
    w.place_agent(2.5, 20.5, 0.0)
    o = w.observe()
    mid = w.cfg.senses.n_rays // 2
    assert o[w.obs_layout.ray_dist][mid] == pytest.approx(1.0)
    assert o[w.obs_layout.ray_type].reshape(-1, N_TYPES)[mid, T_NONE] == 1.0


def test_left_is_left_for_rays_camera_and_turns():
    """Chirality: a landmark on the rat's LEFT shows in the low ray indices AND the left image columns, and
    TURN_LEFT turns towards it (v1 convention: heading decreases)."""
    g = box(9, 9)
    g[0, 4:8] = 2                                                     # red landmark on the north wall (y = 0),
    w = world3d(grid=g)                                               # 40-58° to the left of the gaze below
    w.place_agent(2.5, 4.5, 0.0)                                      # facing +x (east); north is on the left
    o = w.observe()
    L = w.obs_layout
    lm = o[L.ray_type].reshape(-1, N_TYPES)[:, 2]
    assert lm[:8].sum() > 0 and lm[-8:].sum() == 0
    img = w.camera_image().astype(int)
    red = (img[..., 0] > img[..., 1] + 30)                           # wall faces get ambient + headlight only
    assert red[:, :10].sum() > 0 and red[:, -10:].sum() == 0
    h0 = w.heading
    w.step(TURN_LEFT)
    assert ((w.heading - h0 + math.pi) % (2 * math.pi) - math.pi) < -math.radians(20)


def test_whiskers_feel_only_near_things():
    w = world3d(mode="body")
    L = w.obs_layout
    w.place_agent(4.5, 4.5, 0.0)
    assert np.all(w.observe()[L.whiskers] == 0)
    w.place_agent(7.7, 4.5, 0.0)                                      # snout 0.06 cell from the wall ahead
    wh = w.observe()[L.whiskers]
    assert wh[2] > 0.5 and wh[3] > 0.5                                # ±15° whiskers bent
    for _ in range(2):
        o, _ = w.step(FORWARD)                                        # pressing into the wall: still felt
    assert o[L.whiskers][2] > 0.8 and o[L.touch] == 1.0


def test_proprioception_is_body_frame_motion():
    g = np.zeros((15, 15), dtype=np.int8)
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = 1
    w = world3d(grid=g, mode="body")
    L = w.obs_layout
    w.place_agent(3.5, 7.5, 0.7)
    for _ in range(3):
        o, _ = w.step(FORWARD)
    fwd, side, yaw, wl, wr = o[L.proprio]
    assert fwd == pytest.approx(1.0, abs=0.05) and abs(side) < 0.02 and abs(yaw) < 0.05
    assert wl == pytest.approx(wr, abs=0.02)
    for _ in range(2):
        w.step(STAY)                                                  # brake first: a turn straight out of a run
    for _ in range(2):                                                # is still fighting forward momentum
        o, _ = w.step(TURN_RIGHT)
    assert o[L.proprio][2] > 0.5 and o[L.proprio][3] > 0 > o[L.proprio][4]   # turning right: left wheel forward
    for _ in range(3):
        o, _ = w.step(STAY)
    assert np.all(np.abs(o[L.proprio]) < 0.05)


def test_smell_rises_near_food():
    w = world3d(food=[(6, 4)], mode="v1", smell_noise=0.0)
    w.place_agent(1.5, 1.5, 0.0)
    far = w.observe()[w.obs_layout.smell]
    w.place_agent(5.5, 4.5, 0.0)
    assert w.observe()[w.obs_layout.smell] > far


# ---------------------------------------------------------------- the body: physics is real
def test_bump_gives_touch_and_pain_and_walls_hold():
    w = world3d(mode="v1")
    w.place_agent(7.6, 4.5, 0.0)                                      # body shell 0.16 cell from the wall
    o, info = w.step(FORWARD)
    assert info["bumped"] and o[w.obs_layout.touch] == 1.0 and o[w.obs_layout.pain] > 0
    assert w._nose_cells()[0] < 8.0 + 0.02                            # did not pass into the wall


def test_walls_are_solid_over_a_random_life():
    w = World3D(World3DConfig(senses3d=Senses3D(obs_mode="v1")), seed=3)
    rng = stream(3, "walls")
    for a in rng.integers(0, 5, 3000):
        w.step(int(a))
        assert w.grid[int(w.y), int(w.x)] == 0                        # body centre always on floor
        nx, ny = w._nose_cells()
        back = (w.x + 0.9 * (nx - w.x), w.y + 0.9 * (ny - w.y))
        assert w.grid[int(back[1]), int(back[0])] == 0                # snout never sunk into a wall
    assert w.stats["bumps"] > 0 and w.stats["righted"] == 0


def test_inertia_the_body_coasts_after_stopping():
    w = world3d(grid=box(15, 15), mode="v1")
    w.place_agent(3.5, 7.5, 0.0)
    for _ in range(3):
        w.step(FORWARD)
    x0 = w.x
    w.step(STAY)
    coast = w.x - x0
    x1 = w.x
    w.step(STAY)
    assert coast > 0.04 and abs(w.x - x1) < 0.01


def test_wheels_slip_when_pushing_a_wall():
    """Pushing a wall: the efference copy says "full speed ahead", the wheels turn (measured ≈ 0.9-1.2 of nominal),
    the body does not move — the tyres slip. The world pushes back on the motor."""
    w = world3d(mode="body")
    L = w.obs_layout
    w.place_agent(7.6, 4.5, 0.0)
    for _ in range(3):
        o, _ = w.step(FORWARD)
    body_speed, wheel_l, wheel_r = o[L.proprio][0], o[L.proprio][3], o[L.proprio][4]
    assert o[L.motor][0] == pytest.approx(1.0) and o[L.motor][1] == pytest.approx(1.0)
    assert abs(body_speed) < 0.25 and min(wheel_l, wheel_r) - body_speed > 0.5


def test_actions_match_v1_magnitudes_at_steady_state():
    """Calibration: in free space a held FORWARD moves ≈ v1's 0.4 cell per action, a held TURN ≈ 30°."""
    g = np.zeros((30, 30), dtype=np.int8)
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = 1
    w = world3d(grid=g, mode="v1")
    w.place_agent(3.5, 15.5, 0.0)
    for _ in range(3):
        w.step(FORWARD)
    x0 = w.x
    for _ in range(10):
        w.step(FORWARD)
    assert (w.x - x0) / 10 == pytest.approx(w.cfg.physics.step_size, abs=0.02)
    w.step(TURN_RIGHT)
    h0 = w.heading
    for _ in range(6):
        w.step(TURN_RIGHT)
    assert ((w.heading - h0) % (2 * math.pi)) / 6 == pytest.approx(w.cfg.physics.turn_angle, abs=math.radians(2))


# ---------------------------------------------------------------- metabolism: identical to v1
def test_metabolism_identical_to_v1():
    g = box(15, 15)
    hz = np.zeros_like(g, dtype=bool)
    lay = Layout(g, hz, np.zeros((0, 2), np.int64))
    v1 = World(WorldConfig(), seed=4, layout=lay.copy())
    cfg = World3DConfig()
    cfg.senses3d.obs_mode = "v1"
    v2 = World3D(cfg, seed=4, layout=lay.copy())
    for a in stream(4, "metab").integers(0, 5, 400):
        v1.step(int(a))
        v2.step(int(a))
        assert v1.energy == v2.energy                                  # exactly: same costs, same order
    assert v1.stats["faints"] == v2.stats["faints"]


def test_moving_costs_more_than_staying():
    a, b = world3d(mode="v1"), world3d(mode="v1")
    a.place_agent(2.5, 4.5, 0.0)
    b.place_agent(2.5, 4.5, 0.0)
    a.step(FORWARD)
    b.step(STAY)
    assert a.energy < b.energy


def test_eat_with_the_mouth_restores_and_food_respawns():
    w = world3d(food=[(4, 4)], mode="v1")
    w.cfg.physics.respawn_delay = 5
    w.place_agent(4.5, 4.5, math.pi)                                  # mouth 0.4 cell from the food centre
    w.energy = 0.5
    _, info = w.step(EAT)
    assert info["ate"] and w.energy > 0.8
    assert not w.food_active[0]
    _, info = w.step(EAT)
    assert not info["ate"]
    for _ in range(5):
        w.step(STAY)
    assert w.food_active[0]
    w.place_agent(5.2, 4.5, 0.0)                                      # body 0.7 cell away, mouth pointing away
    _, info = w.step(EAT)
    assert not info["ate"]


def test_faint_respawns_but_life_continues():
    w = world3d(mode="v1")
    w.energy = 0.0005
    _, info = w.step(STAY)
    assert info["fainted"] and w.stats["faints"] == 1
    assert w.energy == pytest.approx(w.cfg.physics.faint_energy)
    assert w.t == 1
    assert w.observe()[w.obs_layout.pain] == 1.0
    assert np.all(w.data.qvel == 0)                                    # woke up at rest


def test_efference_copy_discrete_and_motor():
    w = world3d(mode="body")
    o, _ = w.step(TURN_LEFT)
    L = w.obs_layout
    assert o[L.last_action][TURN_LEFT] == 1.0 and o[L.last_action].sum() == 1.0
    assert o[L.motor][0] < 0 < o[L.motor][1]


def test_continuous_actions():
    w = world3d(grid=box(15, 15), mode="body")
    w.place_agent(3.5, 7.5, 0.0)
    e0 = w.energy
    for _ in range(4):
        o, _ = w.step(np.array([1.0, 0.0]))
    assert w.x > 4.5 and o[w.obs_layout.last_action][FORWARD] == 1.0
    h0 = w.heading
    w.step(np.array([0.0, 1.0]))                                       # turn > 0 = right = heading increases
    assert 0 < (w.heading - h0) % (2 * math.pi) < math.pi
    assert w.energy < e0
    with pytest.raises(ValueError):
        w.step(np.zeros(5))


# ---------------------------------------------------------------- NO privileged information (§2.4), every sense
def _random_room(seed):
    rng = stream(seed, "room")
    g = box(13, 11)
    inner = rng.random((9, 11)) < 0.10
    g[1:-1, 1:-1][inner] = 1
    g[3:8, 2:9] = 0
    g[7, 12] = 3
    g[4, 12] = 2
    return g


ROOM_FOOD, ROOM_HAZ = [(8, 5)], [(6, 3)]
ROOM_POSES = [(3.37, 5.61, 0.0), (3.37, 5.61, math.pi / 6), (3.6, 5.3, 11 * math.pi / 6)]
SEQ = [FORWARD, FORWARD, TURN_RIGHT, FORWARD, FORWARD, TURN_LEFT, TURN_LEFT, FORWARD, FORWARD, FORWARD, FORWARD,
       EAT, STAY, FORWARD, TURN_RIGHT, TURN_RIGHT, FORWARD, FORWARD, FORWARD, FORWARD, FORWARD, FORWARD]


def _assert_rich_view(w: World3D):
    seen = set()
    for x, y, h in ROOM_POSES:
        w.place_agent(x, y, h)
        t = w.observe()[w.obs_layout.ray_type].reshape(-1, N_TYPES).sum(0)
        seen |= {i for i in range(N_TYPES) if t[i] > 0}
    assert {T_WALL, T_FOOD, T_HAZARD} <= seen and (seen & {2, 3, 4, 5}), seen


def _same_senses(oa, ob, L: ObsLayout3D):
    """Every non-camera sense identical (1e-5); camera: rasterisation may flip a pixel on an edge, so ≤ 1% of
    values may differ by more than 2/255. Measured 2026-10-03: 0 or 1 pixel of 512."""
    cam = np.zeros(L.size, dtype=bool)
    cam[L.camera] = True
    assert np.allclose(oa[~cam], ob[~cam], atol=1e-5), np.nonzero(~np.isclose(oa[~cam], ob[~cam], atol=1e-5))
    assert np.mean(np.abs(oa[cam] - ob[cam]) > 2 / 255) <= 0.01


def test_observation_does_not_depend_on_absolute_position():
    """Same surroundings shifted by (dx, dy) cells → identical senses — rays, smell, whiskers, proprio, camera —
    at rest AND after a sequence of physical actions."""
    g = _random_room(0)
    a = world3d(grid=g, food=ROOM_FOOD, hazards=ROOM_HAZ, smell_noise=0.0)
    _assert_rich_view(a)
    dx, dy = 5, 3
    g2 = np.ones((g.shape[0] + dy + 2, g.shape[1] + dx + 4), dtype=np.int8)
    g2[dy:dy + g.shape[0], dx:dx + g.shape[1]] = g
    b = world3d(grid=g2, food=[(x + dx, y + dy) for x, y in ROOM_FOOD],
                hazards=[(x + dx, y + dy) for x, y in ROOM_HAZ], smell_noise=0.0)
    L = a.obs_layout
    for x, y, h in ROOM_POSES:
        a.place_agent(x, y, h)
        b.place_agent(x + dx, y + dy, h)
        _same_senses(a.observe(), b.observe(), L)
    a.place_agent(*ROOM_POSES[0])
    b.place_agent(ROOM_POSES[0][0] + dx, ROOM_POSES[0][1] + dy, ROOM_POSES[0][2])
    for act in SEQ:
        oa, _ = a.step(act)
        ob, _ = b.step(act)
        _same_senses(oa, ob, L)


def test_observation_is_egocentric_under_rotation():
    """Rotate the whole world 90° and the rat with it → identical senses, at rest and through physics."""
    g = _random_room(1)
    H, W = g.shape
    a = world3d(grid=g, food=ROOM_FOOD, hazards=ROOM_HAZ, smell_noise=0.0)
    _assert_rich_view(a)
    g2 = np.ascontiguousarray(np.rot90(g))
    rot = lambda x, y: (y, W - 1 - x)
    b = world3d(grid=g2, food=[rot(*c) for c in ROOM_FOOD], hazards=[rot(*c) for c in ROOM_HAZ], smell_noise=0.0)
    L = a.obs_layout
    for x, y, h in ROOM_POSES:
        a.place_agent(x, y, h)
        b.place_agent(y, W - x, h - math.pi / 2)
        _same_senses(a.observe(), b.observe(), L)
    x, y, h = ROOM_POSES[0]
    a.place_agent(x, y, h)
    b.place_agent(y, W - x, h - math.pi / 2)
    for act in SEQ:
        oa, _ = a.step(act)
        ob, _ = b.step(act)
        _same_senses(oa, ob, L)


def test_observation_size_does_not_depend_on_world_size():
    for mode in ("v1", "body", "full"):
        cfg = lambda w, h: World3DConfig(width=w, height=h, senses3d=Senses3D(obs_mode=mode))
        assert World3D(cfg(9, 9), seed=0).observe().shape == World3D(cfg(31, 25), seed=0).observe().shape


def test_plain_walls_carry_no_position_signal():
    """D08 in 3D: every plain wall geom shares one material (colour); only landmark geoms differ."""
    w = World3D(World3DConfig(width=21, height=21), seed=3)
    m = w.model
    wall = [g for g in range(m.ngeom) if w._geom_type[g] == T_WALL]
    assert len(wall) > 5
    assert len({int(m.geom_matid[g]) for g in wall}) == 1
    assert len({tuple(np.round(m.geom_rgba[g], 6)) for g in wall}) == 1


def test_obs_layout_prefix_is_v1():
    v1 = ObsLayout(32)
    L = World3D(seed=0).obs_layout
    assert isinstance(L, ObsLayout3D) and isinstance(L, ObsLayout)
    for name in ("ray_dist", "ray_type", "smell", "touch", "energy", "pain", "last_action"):
        assert getattr(L, name) == getattr(v1, name)
    assert L.v1_size == v1.size and L.size == L.camera.stop
    cfg = World3DConfig()
    cfg.senses3d.obs_mode = "v1"
    w = World3D(cfg, seed=0)
    assert type(w.obs_layout) is ObsLayout and w.observe().shape == (v1.size,)


# ---------------------------------------------------------------- interventions
def test_interventions_are_logged_and_work():
    w = world3d(food=[(4, 4)])
    w.place_agent(2.5, 2.5, 0.0)
    w.set_cell(5, 5, 1)
    assert w.grid[5, 5] == 1
    w.move_food(0, 6, 6)
    assert (w.food_x[0], w.food_y[0]) == (6.5, 6.5)
    assert w.model.geom_pos[w._food_geoms[0]][:2] == pytest.approx((6.5 * 0.25, -6.5 * 0.25))
    w.add_food(2, 6, visible=False)
    w.remove_food()
    assert len(w.food_x) == 0
    kinds = [e["kind"] for e in w.events]
    assert kinds == ["place_agent", "set_cell", "move_food", "add_food", "remove_food"]
    with pytest.raises(ValueError):
        w.set_cell(0, 3, 0)
    with pytest.raises(ValueError):
        w.place_agent(5.5, 5.5, 0.0)                                   # inside the new wall
    with pytest.raises(ValueError):
        w.set_cell(2, 2, 1)                                            # onto the rat


def test_blocking_a_corridor_blocks_the_body():
    g = box(11, 5)
    g[1, :] = 1
    g[3, :] = 1                                                        # a 1-cell corridor along y = 2
    w = world3d(grid=g, mode="v1")
    w.place_agent(2.5, 2.5, 0.0)
    w.set_cell(6, 2, 1)
    for _ in range(15):
        w.step(FORWARD)
    assert w._nose_cells()[0] < 6.0 + 0.02 and w.stats["bumps"] > 0
    w.set_cell(6, 2, 0)
    for _ in range(15):
        w.step(FORWARD)
    assert w.x > 7.0


def test_recompile_keeps_the_body_moving():
    w = world3d(grid=box(15, 15), mode="body")
    w.place_agent(3.5, 7.5, 0.0)
    for _ in range(3):
        w.step(FORWARD)
    q, v = w.data.qpos.copy(), w.data.qvel.copy()
    w.set_cell(10, 2, 1)                                               # far away; forces a model recompile
    assert np.array_equal(w.data.qpos, q) and np.array_equal(w.data.qvel, v)
    x0 = w.x
    w.step(STAY)
    assert w.x - x0 > 0.04                                             # still coasting after the recompile


def test_hidden_food_is_edible_but_invisible():
    w = world3d()
    i = w.add_food(6, 4, visible=False)
    w.place_agent(2.5, 4.5, 0.0)
    assert w.observe()[w.obs_layout.ray_type].reshape(-1, N_TYPES)[:, T_FOOD].sum() == 0
    assert green(w.camera_image()).sum() == 0
    w.place_agent(6.5, 4.5, math.pi)
    w.energy = 0.5
    _, info = w.step(EAT)
    assert info["ate"]


def test_add_food_beyond_prebuilt_slots():
    w = world3d(mode="v1")
    for k in range(12):
        w.add_food(1 + k % 7, 1 + k // 7)
    assert len(w.food_x) == 12 and w._n_slots >= 12
    shown = [g for g in w._food_geoms if w.model.geom_group[g] == 1]
    assert len(shown) == 12


def test_swap_layout_keeps_body_state():
    w = World3D(seed=0)
    w.energy = 0.42
    old = w.grid.copy()
    w.swap_layout(seed=99)
    assert not np.array_equal(old, w.grid)
    assert w.energy == 0.42 and w.t == 0
    assert w.grid[int(w.y), int(w.x)] == 0
    w.step(FORWARD)


def test_smell_and_feed_interventions():
    w = world3d(food=[(4, 4)], mode="v1")
    w.set_smell(False)
    assert w.observe()[w.obs_layout.smell] == 0.0
    w.energy = 0.2
    w.feed(0.5)
    assert w.energy == pytest.approx(0.7)
    assert [e["kind"] for e in w.events][-2:] == ["set_smell", "feed"]


# ---------------------------------------------------------------- no-GL camera and the v1 brains
def test_raycast_camera_matches_gl_roughly():
    w = world3d(food=[(6, 4)], hazards=[(5, 2)])
    w.place_agent(2.5, 4.5, 0.0)
    gl = w.camera_image()
    w.camera_backend = "raycast"
    rc = w.camera_image()
    assert gl.shape == rc.shape
    assert np.array_equal(green(gl).any(0), green(rc).any(0)) or abs(int(green(gl).sum()) - int(green(rc).sum())) <= 4
    assert np.abs(gl.astype(int) - rc.astype(int)).mean() < 40


