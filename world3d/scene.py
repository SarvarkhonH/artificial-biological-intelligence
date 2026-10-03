"""v1 Layout → MuJoCo model (MJCF text). Pure function of (layout, food positions, config).

Frames. v1 cell coordinates (x right, y down the grid rows, heading measured from +x towards +y) map to
MuJoCo metres as  X = x·cell,  Y = −y·cell,  yaw = −heading.  The flip keeps the rat's left/right honest: v1's
"turn_right" (heading +30°) is a clockwise turn seen from above, ray 0 is on the rat's left, and image column 0
of the eye camera is on the rat's left too.

Geom groups (used to decide who sees what):
  0 walls + landmarks      1 food + hazards      2 the rat's own body      3 floor      5 hidden (inactive food)
The rat's eye rays see groups 0–1; its camera renders 0, 1, 3 (never its own head); the viewer renders 0–3.

Collision bits: walls 1, floor 2. The body's round shell 1 (walls only), wheels/casters/feet 2 (floor only).
Wheels are thin ellipsoids (one contact point each): flat cylinders touch the floor at two rims and scrub when
turning in place, which made turns undershoot by 30% (measured 2026-10-03).
Food and hazards do not collide (you walk into a bramble patch; a food mound does not stop you).
"""
from __future__ import annotations

import numpy as np

from world.config import N_LANDMARK_COLORS, T_LANDMARK0

from .config import World3DConfig

GROUP_WALL, GROUP_THING, GROUP_RAT, GROUP_FLOOR, GROUP_HIDDEN = 0, 1, 2, 3, 5

WALL_RGBA = (0.55, 0.55, 0.55, 1.0)
LANDMARK_RGBA = ((0.82, 0.29, 0.36, 1.0), (0.18, 0.53, 0.67, 1.0), (0.93, 0.68, 0.29, 1.0), (0.48, 0.37, 0.65, 1.0))
FOOD_RGBA = (0.23, 0.62, 0.29, 1.0)
HAZARD_RGBA = (0.89, 0.34, 0.18, 1.0)


def floor_tile_png(n: int = 32) -> bytes:
    """One floor tile = one cell: plain board with a thin line centred ON the cell edge (half a line on each
    side of the tile), so the pattern is symmetric under 90° rotations and whole-cell shifts. MuJoCo's builtin
    `mark="edge"` puts the line on one side only. Used ONLY by the human viewer: in the rat's eye even this
    symmetric texture differed by up to 30/255 between a world and its 90°-rotated copy (GPU mipmap level
    selection is not rotation-symmetric), i.e. a faint compass. The rat's floor is plain (rotation test)."""
    import io

    from PIL import Image
    img = np.empty((n, n, 3), np.uint8)
    img[:] = (219, 212, 196)
    line = (184, 176, 158)
    img[[0, n - 1], :] = line
    img[:, [0, n - 1]] = line
    buf = io.BytesIO()
    Image.fromarray(img).save(buf, format="PNG")
    return buf.getvalue()


def assets() -> dict[str, bytes]:
    return {"floor_tile.png": floor_tile_png()}


def _f(*v: float) -> str:
    return " ".join(f"{float(x):.6g}" for x in v)


def wall_boxes(grid: np.ndarray) -> list[tuple[int, int, int, int, int]]:
    """Cover all solid cells with few boxes: (x0, y0, x1, y1, value), inclusive cell ranges.

    Plain walls (1) are merged greedily into rectangles (rows first, then equal row-runs stacked).
    Landmark cells (2..5) stay single so each carries its own colour."""
    H, W = grid.shape
    runs: dict[tuple[int, int], list[int]] = {}           # (x0, x1) → rows where this exact run exists
    boxes = []
    for y in range(H):
        x = 0
        while x < W:
            v = int(grid[y, x])
            if v == 1:
                x0 = x
                while x + 1 < W and grid[y, x + 1] == 1:
                    x += 1
                runs.setdefault((x0, x), []).append(y)
            elif v >= 2:
                boxes.append((x, y, x, y, v))
            x += 1
    for (x0, x1), rows in sorted(runs.items()):
        start = prev = rows[0]
        for y in rows[1:] + [None]:
            if y is not None and y == prev + 1:
                prev = y
                continue
            boxes.append((x0, start, x1, prev, 1))
            if y is not None:
                start = prev = y
    return boxes


def rat_body_xml(cfg: World3DConfig, X: float, Y: float, yaw: float) -> str:
    """The rat-bot, body frame: +x forward, +y left, z up, origin on the floor under the wheel axle.

    COLLISION footprint = a round shell (sphere, radius body_reach) centred on the yaw axis; the rat SHAPE (torso, head,
    snout, ears, tail) is visual only and fits inside it. Why round (measured 2026-10-03, random walk in mazes):
    a rigid elongated body lying along a wall cannot turn in place either way (snout and rump swing in opposite
    directions, one of them into the wall), so 2/3 of turns happened while touching a wall and gave a median of
    4-7° instead of 30°. A real rat escapes by bending its spine; a round footprint is the rigid-body stand-in for a
    flexible one (and why round robots are round). Rotation in place never changes a round footprint.
    """
    b = cfg.body
    r = b.wheel_radius
    half = b.track / 2
    R = b.body_reach
    zc = R + 0.008                                  # shell centre height: its bottom clears the floor by 8 mm
    vis = 'contype="0" conaffinity="0" group="2" mass="0"'
    slip = 'condim="1" priority="1" friction="0 0 0" contype="2" conaffinity="2" group="2"'
    return f"""
    <body name="rat" pos="{_f(X, Y, 0.0005)}" euler="0 0 {yaw:.9g}">
      <freejoint name="root"/>
      <site name="imu" pos="0 0 0.03" size="0.004"/>
      <site name="skin" type="sphere" pos="0 0 {zc:.6g}" size="{R + 0.004:.6g}" rgba="0 0 0 0"/>
      <camera name="eye" pos="{_f(b.eye_x, 0, b.eye_z)}" xyaxes="0 -1 0 0 0 1" fovy="{cfg.camera_fovy:.6g}"/>
      <!-- collision shell: a SPHERE (sphere-box contact is analytic in MuJoCo). A cylinder puck was tried first: at
           the end corner of a wall box its convex-collision normal sometimes pointed into the wall and the body sank
           up to 17 mm in (2026-10-03). The shell touches walls only; wheels, casters and feet carry it on the floor. -->
      <geom name="puck" type="sphere" pos="0 0 {zc:.6g}" size="{R:.6g}" mass="0.01" contype="1" conaffinity="1"
            group="2" rgba="0 0 0 0" friction="{_f(b.wall_friction, 0.005, 0.0001)}"/>
      <geom name="belly" type="ellipsoid" pos="0 0 0.03" size="0.045 0.03 0.02" mass="0.24" contype="0" conaffinity="0"
            group="2" rgba="0 0 0 0"/>
      <geom name="torso" type="capsule" fromto="-0.033 0 0.036 0.008 0 0.036" size="0.026" material="fur" {vis}/>
      <geom name="head" type="ellipsoid" pos="0.03 0 0.042" size="0.022 0.019 0.019" material="fur" {vis}/>
      <geom name="snout" type="ellipsoid" pos="0.049 0 0.036" size="0.011 0.009 0.008" material="fur" {vis}/>
      <geom name="ear_l" type="sphere" pos="0.022 0.015 0.06" size="0.0075" material="skin" {vis}/>
      <geom name="ear_r" type="sphere" pos="0.022 -0.015 0.06" size="0.0075" material="skin" {vis}/>
      <geom name="eye_l" type="sphere" pos="0.042 0.012 0.047" size="0.004" rgba="0.05 0.05 0.05 1" {vis}/>
      <geom name="eye_r" type="sphere" pos="0.042 -0.012 0.047" size="0.004" rgba="0.05 0.05 0.05 1" {vis}/>
      <geom name="nose" type="sphere" pos="0.059 0 0.037" size="0.0032" material="skin" {vis}/>
      <geom name="tail" type="capsule" fromto="-0.056 0 0.028 -0.16 0 0.008" size="0.0042" material="skin" {vis}/>
      <!-- stance: wheels + FRONT caster carry the body (centre of mass ahead of the axle via the ballast); the rear
           caster sits `rear_caster_lift` up and only stops it tipping back. Both casters down = 4 points,
           statically indeterminate: the casters took > half the weight and turns starved of traction. -->
      <geom name="ballast" type="sphere" pos="0.03 0 0.016" size="0.01" mass="{b.ballast_mass:.6g}" contype="0"
            conaffinity="0" group="2" rgba="0 0 0 0"/>
      <geom name="caster_f" type="sphere" pos="0.042 0 0.008" size="0.008" mass="0.002" {slip} rgba="0 0 0 0"/>
      <geom name="caster_b" type="sphere" pos="{_f(-0.042, 0, 0.008 + b.rear_caster_lift)}" size="0.008" mass="0.002"
            {slip} rgba="0 0 0 0"/>
      <!-- feet: splayed, frictionless, 3 mm above the floor; they touch only when the body leans (> ~6°) and stop
           it rolling over (without them sideways wall strikes tipped the narrow-track body: 2 per 640 steps). -->
      <geom name="foot_fl" type="sphere" pos="0.03 0.03 0.009" size="0.006" mass="0.002" {slip} material="skin"/>
      <geom name="foot_fr" type="sphere" pos="0.03 -0.03 0.009" size="0.006" mass="0.002" {slip} material="skin"/>
      <geom name="foot_bl" type="sphere" pos="-0.035 0.03 0.009" size="0.006" mass="0.002" {slip} material="skin"/>
      <geom name="foot_br" type="sphere" pos="-0.035 -0.03 0.009" size="0.006" mass="0.002" {slip} material="skin"/>
      <body name="wheel_l" pos="{_f(0, half, r)}">
        <joint name="wl" type="hinge" axis="0 1 0" damping="0.00002" armature="{b.wheel_armature:.6g}"/>
        <geom type="ellipsoid" size="{_f(r, 0.006, r)}" mass="0.01" friction="{_f(b.friction, 0.005, 0.0001)}"
              contype="2" conaffinity="2" group="2" rgba="0.15 0.13 0.12 1"/>
      </body>
      <body name="wheel_r" pos="{_f(0, -half, r)}">
        <joint name="wr" type="hinge" axis="0 1 0" damping="0.00002" armature="{b.wheel_armature:.6g}"/>
        <geom type="ellipsoid" size="{_f(r, 0.006, r)}" mass="0.01" friction="{_f(b.friction, 0.005, 0.0001)}"
              contype="2" conaffinity="2" group="2" rgba="0.15 0.13 0.12 1"/>
      </body>
    </body>"""


def build_mjcf(grid: np.ndarray, hazard: np.ndarray, food_x: np.ndarray, food_y: np.ndarray, n_slots: int,
               cfg: World3DConfig, rat_pose: tuple[float, float, float] = (0.0, 0.0, 0.0)) -> str:
    """rat_pose = (X, Y, yaw) in MuJoCo metres/radians (the env restores the full state after compiling)."""
    b = cfg.body
    cs = b.cell_size
    H, W = grid.shape
    half_floor = cs * (max(H, W) + 2)                     # a multiple of the cell: floor lines stay on cell edges
    wh = b.wall_height
    parts = []
    for x0, y0, x1, y1, v in wall_boxes(grid):
        cx, cy = (x0 + x1 + 1) / 2 * cs, -(y0 + y1 + 1) / 2 * cs
        sx, sy = (x1 - x0 + 1) * cs / 2, (y1 - y0 + 1) * cs / 2
        mat = "wall" if v == 1 else f"lm{(v - T_LANDMARK0) % N_LANDMARK_COLORS}"
        parts.append(f'<geom name="w{len(parts)}_{v}" type="box" pos="{_f(cx, cy, wh / 2)}" size="{_f(sx, sy, wh / 2)}" '
                     f'material="{mat}" group="0" contype="1" conaffinity="1" friction="0.3 0.005 0.0001"/>')
    hz_r = cfg.senses.hazard_radius * cs
    hy, hx = np.nonzero(hazard)
    for i, (x, y) in enumerate(zip(hx, hy)):
        parts.append(f'<geom name="haz{i}" type="cylinder" pos="{_f((x + 0.5) * cs, -(y + 0.5) * cs, 0.045)}" '
                     f'size="{_f(hz_r, 0.045)}" material="hazard" group="1" contype="0" conaffinity="0"/>')
    fr = cfg.senses.food_radius * cs * 1.12               # mound radius at the floor; at eye height ≈ food_radius
    for i in range(n_slots):
        if i < len(food_x):
            pos = _f(food_x[i] * cs, -food_y[i] * cs, 0)
        else:
            pos = _f(0, 0, -1)
        parts.append(f'<geom name="food{i}" type="ellipsoid" pos="{pos}" size="{_f(fr, fr, 0.08)}" '
                     f'material="food" group="1" contype="0" conaffinity="0"/>')
    X, Y, yaw = rat_pose
    lm_mats = "\n    ".join(f'<material name="lm{k}" rgba="{_f(*c)}" specular="0.05"/>' for k, c in enumerate(LANDMARK_RGBA))
    return f"""<mujoco model="kalamush_world3d">
  <compiler angle="radian" autolimits="true"/>
  <option timestep="{b.timestep:.6g}" integrator="implicitfast"/>
  <statistic extent="1" center="0 0 0"/>
  <visual>
    <global offwidth="960" offheight="720"/>
    <map znear="0.002" zfar="60"/>
    <headlight ambient="0.38 0.38 0.38" diffuse="0.3 0.3 0.3" specular="0 0 0"/>
    <quality shadowsize="0"/>
  </visual>
  <asset>
    <texture name="sky" type="skybox" builtin="gradient" rgb1="0.78 0.84 0.9" rgb2="0.32 0.3 0.28" width="64" height="64"/>
    <texture name="floortex" type="2d" file="floor_tile.png"/>
    <material name="floor" rgba="0.859 0.831 0.769 1" specular="0"/>
    <material name="floor_grid" texture="floortex" texrepeat="{_f(1 / cs, 1 / cs)}" texuniform="true" specular="0"/>
    <material name="wall" rgba="{_f(*WALL_RGBA)}" specular="0.05"/>
    {lm_mats}
    <material name="food" rgba="{_f(*FOOD_RGBA)}" specular="0.1"/>
    <material name="hazard" rgba="{_f(*HAZARD_RGBA)}" specular="0.05"/>
    <material name="fur" rgba="0.56 0.49 0.43 1" specular="0.05"/>
    <material name="skin" rgba="0.86 0.62 0.6 1" specular="0.05"/>
  </asset>
  <worldbody>
    <light name="sun" directional="true" pos="0 0 5" dir="0 0 -1" diffuse="0.55 0.55 0.55" specular="0 0 0" castshadow="false"/>
    <geom name="floor" type="plane" size="{_f(half_floor, half_floor, 0.05)}" material="floor" group="3"
          contype="2" conaffinity="2" friction="{_f(b.friction, 0.005, 0.0001)}"/>
    {chr(10).join('    ' + p for p in parts)}
    {rat_body_xml(cfg, X, Y, yaw)}
  </worldbody>
  <actuator>
    <velocity name="motor_l" joint="wl" kv="{b.wheel_kv:.6g}" ctrlrange="-200 200" forcerange="{_f(-b.wheel_torque, b.wheel_torque)}"/>
    <velocity name="motor_r" joint="wr" kv="{b.wheel_kv:.6g}" ctrlrange="-200 200" forcerange="{_f(-b.wheel_torque, b.wheel_torque)}"/>
  </actuator>
  <sensor>
    <touch name="skin" site="skin"/>
    <velocimeter name="vel" site="imu"/>
    <gyro name="gyro" site="imu"/>
    <jointvel name="wl_vel" joint="wl"/>
    <jointvel name="wr_vel" joint="wr"/>
  </sensor>
</mujoco>
"""
