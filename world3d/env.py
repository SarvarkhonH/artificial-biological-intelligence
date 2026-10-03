"""World v2: the same life in real physics (MuJoCo, D22 / D29).

    world = World3D(World3DConfig(), seed=0)
    obs = world.observe()
    obs, info = world.step(action)          # action: int 0..4 (v1 set) or array (forward, turn[, eat]) in [-1, 1]

Same contract as `world.env.World` (D01): no reward; `obs` is the ONLY thing an agent may read; `info` and every
attribute of World3D are privileged (metrics, rendering, benchmarks). Same layouts (world.generate, same seed
stream), same metabolism numbers (world.config.Physics), same interventions.

What is new and real here:
- the body is a rigid multibody (round collision shell, two driven wheels, caster, feet; rat-shaped visual) moved by
  velocity-servo motors over 40 physics substeps per action: inertia (it coasts after stopping), collisions (walls
  push back), wheel slip;
- vision is computed in 3D from the eye: 32 rays (v1-compatible distance + type) AND an RGB camera image;
- touch is a contact-force sensor on the skin; whiskers are short rays from the snout;
- proprioception: body-frame velocities, yaw rate, wheel speeds (no position, no heading, no map).
"""
from __future__ import annotations

import math
import warnings
from dataclasses import dataclass

import mujoco
import numpy as np

from common.seeding import stream
from world.config import (EAT, FORWARD, N_ACTIONS, N_TYPES, STAY, T_FOOD, T_HAZARD, TURN_LEFT, TURN_RIGHT,
                          WorldConfig)
from world.env import ObsLayout
from world.generate import Layout, floor_cells, generate

from . import scene as S
from .config import World3DConfig, as_3d

N_PROPRIO = 5          # forward speed, sideways speed (+ right), yaw rate (+ turning right), left wheel, right wheel
N_MOTOR = 2            # efference copy of the motor command: left and right wheel speed targets
FOOD_SPARE_SLOTS = 8   # pre-built food geoms for add_food without recompiling the model
WHISKER_BASE = 0.025   # m behind the snout tip where whisker rays start


@dataclass(frozen=True)
class ObsLayout3D(ObsLayout):
    """v1's ObsLayout, extended. Indices 0 .. v1_size-1 are EXACTLY v1's layout (rays, smell, touch, energy,
    pain, efference), so every brain written for v1 reads the same senses at the same places. The new senses
    follow after: whiskers, proprioception, motor efference copy, camera pixels (row-major H×W×C, 0..1)."""
    n_whiskers: int = 0
    n_proprio: int = 0
    n_motor: int = 0
    cam_h: int = 0
    cam_w: int = 0
    cam_c: int = 3

    @property
    def v1_size(self) -> int:
        return ObsLayout.size.fget(self)

    @property
    def whiskers(self) -> slice:          # deflection 0..1 (1 = something touches the whisker base)
        s = self.v1_size
        return slice(s, s + self.n_whiskers)

    @property
    def proprio(self) -> slice:
        s = self.whiskers.stop
        return slice(s, s + self.n_proprio)

    @property
    def motor(self) -> slice:
        s = self.proprio.stop
        return slice(s, s + self.n_motor)

    @property
    def camera(self) -> slice:
        s = self.motor.stop
        return slice(s, s + self.cam_h * self.cam_w * self.cam_c)

    @property
    def size(self) -> int:
        return self.camera.stop


def make_obs_layout(cfg: World3DConfig) -> ObsLayout:
    s3 = cfg.senses3d
    if s3.obs_mode == "v1":
        return ObsLayout(cfg.senses.n_rays)
    if s3.obs_mode not in ("body", "full"):
        raise ValueError(f"unknown obs_mode {s3.obs_mode!r}")
    cam = s3.obs_mode == "full"
    return ObsLayout3D(cfg.senses.n_rays, n_whiskers=len(cfg.body.whisker_angles), n_proprio=N_PROPRIO,
                       n_motor=N_MOTOR, cam_h=s3.camera_h if cam else 0, cam_w=s3.camera_w if cam else 0)


# ---------------------------------------------------------------------------------------------- rendering
def _new_gl_context():
    from mujoco import gl_context
    if gl_context.GLContext is None:
        raise RuntimeError("no OpenGL backend available to MuJoCo")
    return gl_context.GLContext(960, 720)


def _make_current(ctx) -> None:
    """glfwMakeContextCurrent costs ~0.6 ms on this Windows machine — more than the render. Skip it when this
    context is already current; the check asks GLFW itself (a cached flag could be fooled by another renderer)."""
    win = getattr(ctx, "_context", None)
    if win is not None:
        try:
            import ctypes

            import glfw
            cur = glfw.get_current_context()
            if cur and ctypes.cast(cur, ctypes.c_void_p).value == ctypes.cast(win, ctypes.c_void_p).value:
                return
        except Exception:
            pass
    ctx.make_current()


class GLView:
    """Minimal offscreen renderer: its OWN hidden OpenGL context (as mujoco.Renderer does), rebound to a new
    model after a recompile. Sharing one GL context between several worlds' MjrContexts gave wrong images
    (another world's view) once a second world existed — found by the translation test, 2026-10-03."""

    def __init__(self, model: mujoco.MjModel):
        self.ctx = _new_gl_context()
        self.con = None
        self.bind(model)

    def bind(self, model: mujoco.MjModel) -> None:
        _make_current(self.ctx)
        if self.con is not None:
            self.con.free()
        self.con = mujoco.MjrContext(model, mujoco.mjtFontScale.mjFONTSCALE_100.value)
        mujoco.mjr_setBuffer(mujoco.mjtFramebuffer.mjFB_OFFSCREEN.value, self.con)
        self.scene = mujoco.MjvScene(model, maxgeom=max(1000, 4 * model.ngeom))

    def render(self, model, data, cam: mujoco.MjvCamera, opt: mujoco.MjvOption, width: int, height: int) -> np.ndarray:
        _make_current(self.ctx)
        mujoco.mjv_updateScene(model, data, opt, None, cam, mujoco.mjtCatBit.mjCAT_ALL.value, self.scene)
        rect = mujoco.MjrRect(0, 0, width, height)
        mujoco.mjr_setBuffer(mujoco.mjtFramebuffer.mjFB_OFFSCREEN.value, self.con)
        mujoco.mjr_render(rect, self.scene, self.con)
        out = np.empty((height, width, 3), np.uint8)
        mujoco.mjr_readPixels(out, None, rect, self.con)
        return np.flipud(out)

    def close(self) -> None:
        try:
            if self.con is not None:
                _make_current(self.ctx)
                self.con.free()
            self.ctx.free()
        except Exception:
            pass
        self.con = None


def _groups(*on: int) -> np.ndarray:
    g = np.zeros(6, np.uint8)
    g[list(on)] = 1
    return g


RAY_GROUPS = _groups(S.GROUP_WALL, S.GROUP_THING)                   # what the eyes and whiskers can hit
EYE_GROUPS = _groups(S.GROUP_WALL, S.GROUP_THING, S.GROUP_FLOOR)    # what the camera shows (never its own head)
VIEW_GROUPS = _groups(S.GROUP_WALL, S.GROUP_THING, S.GROUP_RAT, S.GROUP_FLOOR)
SKY_TOP, SKY_BOTTOM = np.array([0.78, 0.84, 0.9]), np.array([0.32, 0.3, 0.28])
FLOOR_RGB = np.array([219, 212, 196]) / 255.0


def _yaw(q: np.ndarray) -> float:
    return math.atan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] * q[2] + q[3] * q[3]))


class World3D:
    def __init__(self, config: WorldConfig | None = None, seed: int = 0, layout: Layout | None = None):
        self.cfg: World3DConfig = as_3d(config)
        self.seed = seed
        self.obs_layout = make_obs_layout(self.cfg)
        self._rng = stream(seed, "world.dynamics")
        self.t = 0
        self.events: list[dict] = []
        self.stats = dict(faints=0, food_eaten=0, bumps=0, touches=0, hazard_steps=0, eat_misses=0, righted=0)
        self.energy = self.cfg.physics.start_energy
        self.pain = 0.0
        self.touch = 0.0
        self.last_action = -1
        self.motor_cmd = np.zeros(2)        # last wheel rim-speed targets, as a fraction of the nominal forward speed
        self.model: mujoco.MjModel | None = None
        self.data: mujoco.MjData | None = None
        self._gl: GLView | None = None
        self._gl_failed = False
        self.camera_backend = self.cfg.senses3d.camera_backend
        self._obs = np.zeros(self.obs_layout.size, dtype=np.float32)
        self.load_layout(layout if layout is not None else generate(self.cfg, stream(seed, "world.layout")))
        self.place_agent_random()
        self.events.clear()

    # ------------------------------------------------------------------ layout → physics model
    def load_layout(self, layout: Layout, keep_body: bool = False) -> None:
        self.grid = np.ascontiguousarray(layout.grid, dtype=np.int8)
        self.hazard = np.ascontiguousarray(layout.hazard, dtype=bool)
        fc = np.asarray(layout.food_cells, dtype=np.float64).reshape(-1, 2)
        self.food_x = fc[:, 0] + 0.5
        self.food_y = fc[:, 1] + 0.5
        n = len(fc)
        self.food_active = np.ones(n, dtype=bool)
        self.food_visible = np.ones(n, dtype=bool)
        self.food_respawn = np.ones(n, dtype=bool)
        self.food_timer = np.zeros(n, dtype=np.int64)
        self._update_floor()
        self._build(keep_body=keep_body)

    def _update_floor(self) -> None:
        self._floor = floor_cells(self.grid)
        self._safe_floor = self._floor[~self.hazard[self._floor[:, 1], self._floor[:, 0]]]

    def layout(self) -> Layout:
        fc = np.stack([np.floor(self.food_x), np.floor(self.food_y)], axis=1).astype(np.int64)
        return Layout(self.grid.copy(), self.hazard.copy(), fc)

    def _build(self, keep_body: bool) -> None:
        """(Re)compile the MuJoCo model from the current layout. With keep_body the rat's full physical state
        (pose, velocities, wheel angles, time) survives the recompile — needed for mid-life interventions."""
        saved = None
        if keep_body and self.data is not None:
            saved = (self.data.qpos.copy(), self.data.qvel.copy(), self.data.ctrl.copy(), self.data.time)
        n_slots = len(self.food_x) + FOOD_SPARE_SLOTS
        xml = S.build_mjcf(self.grid, self.hazard, self.food_x, self.food_y, n_slots, self.cfg)
        m = mujoco.MjModel.from_xml_string(xml, S.assets())
        d = mujoco.MjData(m)
        self.model, self.data = m, d
        self._n_slots = n_slots
        self._rat = m.body("rat").id
        self._eye_cam = m.camera("eye").id
        self._skin = m.sensor("skin").adr[0]
        self._vel = m.sensor("vel").adr[0]
        self._gyro = m.sensor("gyro").adr[0]
        self._wl = m.sensor("wl_vel").adr[0]
        self._wr = m.sensor("wr_vel").adr[0]
        self._food_geoms = np.array([m.geom(f"food{i}").id for i in range(n_slots)])
        # what each geom IS, in v1's vision vocabulary (plain wall = 1, landmark colours 2..5, food, hazard)
        gtype = np.zeros(m.ngeom, dtype=np.int8)
        for g in range(m.ngeom):
            name = m.geom(g).name
            if name.startswith("w") and "_" in name:
                gtype[g] = int(name.split("_")[1])
            elif name.startswith("haz"):
                gtype[g] = T_HAZARD
            elif name.startswith("food"):
                gtype[g] = T_FOOD
        self._geom_type = gtype
        rgb = np.zeros((m.ngeom, 3))
        for g in range(m.ngeom):
            mat = m.geom_matid[g]
            rgb[g] = m.mat_rgba[mat, :3] if mat >= 0 else m.geom_rgba[g, :3]
        rgb[m.geom("floor").id] = FLOOR_RGB
        self._geom_rgb = rgb
        self._rest_z = self._settled_height(m)
        self._sync_food()
        if saved is not None:
            d.qpos[:], d.qvel[:], d.ctrl[:], d.time = saved
        mujoco.mj_forward(m, d)
        if self._gl is not None:
            self._gl.bind(m)
        self._eye_opt = mujoco.MjvOption()
        self._eye_opt.geomgroup[:] = EYE_GROUPS
        self._eye_camera = mujoco.MjvCamera()
        self._eye_camera.type = mujoco.mjtCamera.mjCAMERA_FIXED.value
        self._eye_camera.fixedcamid = self._eye_cam
        self._prep_vision()

    @staticmethod
    def _settled_height(m: mujoco.MjModel) -> float:
        """Height at which the body rests on its soft wheel contacts, measured by letting it settle off-maze
        (planes are infinite for collision). Placing it there avoids a settling transient that made the first
        turn after the experimenter's hand ~20° instead of ~28° (measured 2026-10-03)."""
        d = mujoco.MjData(m)
        d.qpos[0:3] = (-50.0, 50.0, 0.0)
        d.qpos[3:7] = (1.0, 0.0, 0.0, 0.0)
        mujoco.mj_step(m, d, nstep=200)
        return float(d.qpos[2])

    def _sync_food(self) -> None:
        m = self.model
        cs = self.cfg.body.cell_size
        n = len(self.food_x)
        if n > self._n_slots:
            raise RuntimeError("food slots exhausted")      # _build always allocates n + spare
        for k, g in enumerate(self._food_geoms):
            if k < n:
                m.geom_pos[g] = (self.food_x[k] * cs, -self.food_y[k] * cs, 0.0)
                shown = bool(self.food_active[k] and self.food_visible[k])
            else:
                m.geom_pos[g] = (0.0, 0.0, -1.0)
                shown = False
            m.geom_group[g] = S.GROUP_THING if shown else S.GROUP_HIDDEN
        if self.data is not None:
            mujoco.mj_kinematics(m, self.data)

    # ------------------------------------------------------------------ pose (privileged; v1 cell coordinates)
    @property
    def x(self) -> float:
        return float(self.data.qpos[0] / self.cfg.body.cell_size)

    @property
    def y(self) -> float:
        return float(-self.data.qpos[1] / self.cfg.body.cell_size)

    @property
    def heading(self) -> float:
        return float((-_yaw(self.data.qpos[3:7])) % (2 * math.pi))

    def _set_pose(self, x: float, y: float, heading: float) -> None:
        cs = self.cfg.body.cell_size
        d = self.data
        yaw = -heading
        d.qpos[0:3] = (x * cs, -y * cs, self._rest_z)
        d.qpos[3:7] = (math.cos(yaw / 2), 0.0, 0.0, math.sin(yaw / 2))
        d.qvel[:] = 0.0
        d.ctrl[:] = 0.0
        mujoco.mj_forward(self.model, d)

    def _penetrates_wall(self) -> bool:
        d = self.data
        if d.ncon == 0:
            return False
        geoms = d.contact.geom[: d.ncon]
        dist = d.contact.dist[: d.ncon]
        walls = self._geom_type[geoms] > 0
        walls &= (self._geom_type[geoms] != T_FOOD) & (self._geom_type[geoms] != T_HAZARD)
        return bool(np.any(walls.any(1) & (dist < -1e-4)))

    # ------------------------------------------------------------------ senses
    def _prep_vision(self) -> None:
        s, b = self.cfg.senses, self.cfg.body
        n = s.n_rays
        # ray i sweeps from the rat's left (i = 0) to its right; body frame: +x forward, +y left
        ang = 0.5 * s.fov - s.fov * np.arange(n) / (n - 1) if n > 1 else np.zeros(1)
        self._ray_body = np.stack([np.cos(ang), np.sin(ang), np.zeros(n)], 1)
        wa = -np.radians(np.asarray(b.whisker_angles, dtype=np.float64))      # + right → negative yaw offset
        self._whisk_body = np.stack([np.cos(wa), np.sin(wa), np.zeros(len(wa))], 1)
        self._ray_id = np.zeros(n, np.int32)
        self._ray_d = np.zeros(n)
        self._w_id = np.zeros(len(wa), np.int32)
        self._w_d = np.zeros(len(wa))
        W, H = self.cfg.senses3d.camera_w, self.cfg.senses3d.camera_h
        th = math.tan(math.radians(self.cfg.camera_fovy) / 2)
        cx = (2 * (np.arange(W) + 0.5) / W - 1) * th * W / H
        cy = (1 - 2 * (np.arange(H) + 0.5) / H) * th
        X, Y = np.meshgrid(cx, cy)
        dirs = np.stack([X, Y, -np.ones_like(X)], -1).reshape(-1, 3)
        self._pix_cam = dirs / np.linalg.norm(dirs, axis=1, keepdims=True)
        self._pix_id = np.zeros(W * H, np.int32)
        self._pix_d = np.zeros(W * H)
        self._pix_n = np.zeros(W * H * 3)

    def _body_frame(self) -> tuple[np.ndarray, np.ndarray]:
        return self.data.xpos[self._rat], self.data.xmat[self._rat].reshape(3, 3)

    def _rays(self, origin_body, dirs_body, cutoff, ids, dist) -> None:
        p, R = self._body_frame()
        pnt = p + R @ origin_body
        vec = (dirs_body @ R.T).ravel()
        mujoco.mj_multiRay(self.model, self.data, pnt, vec, RAY_GROUPS, 1, -1, ids, dist, None, len(ids), cutoff)

    def _nose_cells(self) -> tuple[float, float]:
        b = self.cfg.body
        p, R = self._body_frame()
        q = p + R @ np.array([b.nose_x, 0.0, b.nose_z])
        return q[0] / b.cell_size, -q[1] / b.cell_size

    def _smell(self) -> float:
        s = self.cfg.senses
        on = self.food_active
        nx, ny = self._nose_cells()
        if on.any():
            d2 = (self.food_x[on] - nx) ** 2 + (self.food_y[on] - ny) ** 2
            v = s.smell_gain * float(np.exp(-d2 / (2 * s.smell_sigma ** 2)).sum())
        else:
            v = 0.0
        v += s.smell_noise * float(self._rng.standard_normal())
        return min(max(v, 0.0), 1.0)

    def camera_image(self) -> np.ndarray:
        """What the rat's own eye sees right now: uint8 [H, W, 3]. Sensory, not privileged."""
        s3 = self.cfg.senses3d
        if self.camera_backend in ("gl", "auto") and not self._gl_failed:
            try:
                if self._gl is None:
                    self._gl = GLView(self.model)
                img = self._gl.render(self.model, self.data, self._eye_camera, self._eye_opt, s3.camera_w, s3.camera_h)
                self.camera_backend = "gl"
                return img
            except Exception as e:                      # no OpenGL (e.g. a headless service): say so, fall back
                if self.cfg.senses3d.camera_backend == "gl":
                    raise
                self._gl_failed = True
                warnings.warn(f"World3D: OpenGL camera unavailable ({e!r}); using the mj_multiRay camera")
        self.camera_backend = "raycast"
        return self._raycast_image()

    def _raycast_image(self) -> np.ndarray:
        """No-GL camera: one mj_multiRay per pixel from the eye, flat colour + simple Lambert light (headlight
        and a light from straight above) + a vertical sky gradient. Approximates the GL image; no textures."""
        m, d = self.model, self.data
        s3 = self.cfg.senses3d
        p = d.cam_xpos[self._eye_cam]
        R = d.cam_xmat[self._eye_cam].reshape(3, 3)
        dirs = self._pix_cam @ R.T
        mujoco.mj_multiRay(m, d, p, dirs.ravel(), EYE_GROUPS, 1, -1, self._pix_id, self._pix_d, self._pix_n,
                           len(self._pix_id), 60.0)
        nrm = self._pix_n.reshape(-1, 3)
        hit = self._pix_id >= 0
        light = 0.38 + 0.3 * np.abs((nrm * dirs).sum(1)) + 0.55 * np.clip(nrm[:, 2], 0, 1)
        col = self._geom_rgb[np.maximum(self._pix_id, 0)] * np.minimum(light, 1.0)[:, None]
        t = (np.clip(dirs[:, 2], -1, 1) + 1) / 2
        sky = SKY_BOTTOM[None] * (1 - t[:, None]) + SKY_TOP[None] * t[:, None]
        img = np.where(hit[:, None], col, sky)
        return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).reshape(s3.camera_h, s3.camera_w, 3)

    def observe(self) -> np.ndarray:
        s, b, s3 = self.cfg.senses, self.cfg.body, self.cfg.senses3d
        L = self.obs_layout
        cs = b.cell_size
        o = self._obs
        o[:] = 0.0
        # eyes: v1-compatible rays, cast in 3D from the eye, horizontal in the head frame
        self._rays(np.array([b.eye_x, 0.0, b.eye_z]), self._ray_body, s.max_range * cs, self._ray_id, self._ray_d)
        dist = self._ray_d / cs
        seen = (self._ray_id >= 0) & (dist <= s.max_range)
        types = np.where(seen, self._geom_type[np.maximum(self._ray_id, 0)], 0)
        o[L.ray_dist] = np.where(seen, dist, s.max_range) / s.max_range
        o[L.ray_type.start + np.arange(s.n_rays) * N_TYPES + types] = 1.0     # one-hot, row-major [ray, type]
        o[L.smell] = self._smell() if s.smell_enabled else 0.0
        o[L.touch] = self.touch
        o[L.energy] = self.energy
        o[L.pain] = min(self.pain, 1.0)
        if self.last_action >= 0:
            o[L.last_action.start + self.last_action] = 1.0
        if isinstance(L, ObsLayout3D):
            # whisker rays start inside the head, WHISKER_BASE behind the snout tip: a snout pressed into a wall
            # (soft contact penetrates ~1-3 mm) would otherwise start the rays inside the wall and feel nothing
            wl = b.whisker_len * cs
            self._rays(np.array([b.nose_x - WHISKER_BASE, 0.0, b.nose_z]), self._whisk_body, wl + WHISKER_BASE,
                       self._w_id, self._w_d)
            reach = np.clip(self._w_d - WHISKER_BASE, 0.0, None)
            hitw = (self._w_id >= 0) & (reach <= wl)
            o[L.whiskers] = np.where(hitw, 1.0 - reach / wl, 0.0)
            sd = self.data.sensordata
            v_nom = self.cfg.v_forward
            w_nom = v_nom / b.wheel_radius
            pro = np.array([sd[self._vel] / v_nom, -sd[self._vel + 1] / v_nom, -sd[self._gyro + 2] / self.cfg.yaw_rate,
                            sd[self._wl] / w_nom, sd[self._wr] / w_nom])
            o[L.proprio] = np.clip(pro, -s3.proprio_clip, s3.proprio_clip)
            o[L.motor] = self.motor_cmd
            if L.cam_h:
                o[L.camera] = self.camera_image().ravel() / 255.0
        return o.copy()

    # ------------------------------------------------------------------ dynamics
    def _command(self, action) -> tuple[int, float, float, bool, float]:
        """→ (efference label, left rim speed, right rim speed, eat?, extra energy cost)."""
        p = self.cfg.physics
        v = self.cfg.v_forward * self.cfg.body.forward_gain
        u = self.cfg.yaw_rate * self.cfg.body.track / 2 * self.cfg.body.turn_gain
        if np.ndim(action) == 0:
            a = int(action)
            if not 0 <= a < N_ACTIONS:
                raise ValueError(f"action {a} out of range")
            if a == FORWARD:
                return a, v, v, False, p.move_cost
            if a == TURN_LEFT:
                return a, -u, u, False, p.turn_cost
            if a == TURN_RIGHT:
                return a, u, -u, False, p.turn_cost
            return a, 0.0, 0.0, a == EAT, 0.0
        c = np.asarray(action, dtype=np.float64).ravel()
        if c.size not in (2, 3):
            raise ValueError("continuous action = (forward, turn[, eat]) in [-1, 1]; turn > 0 turns right")
        fwd, turn = float(np.clip(c[0], -1, 1)), float(np.clip(c[1], -1, 1))
        eat = c.size == 3 and c[2] >= 0.5
        label = EAT if eat else (TURN_RIGHT if turn > 0 else TURN_LEFT) if abs(turn) > abs(fwd) else \
            (FORWARD if fwd > 0.1 else STAY)
        return label, fwd * v + turn * u, fwd * v - turn * u, eat, p.move_cost * abs(fwd) + p.turn_cost * abs(turn)

    def step(self, action) -> tuple[np.ndarray, dict]:
        p, b = self.cfg.physics, self.cfg.body
        m, d = self.model, self.data
        label, left, right, eat, cost = self._command(action)
        self.t += 1
        pain = 0.0
        ate = False
        e = self.energy - p.base_decay - cost
        d.ctrl[0] = left / b.wheel_radius
        d.ctrl[1] = right / b.wheel_radius
        self.motor_cmd[:] = (left / self.cfg.v_forward, right / self.cfg.v_forward)
        peak = 0.0
        sd = d.sensordata
        k = self._skin
        for _ in range(self.cfg.substeps):
            mujoco.mj_step(m, d)
            f = sd[k]
            if f > peak:
                peak = f
        touch = 1.0 if peak > b.touch_force else 0.0
        bumped = peak > b.bump_force
        if touch:
            self.stats["touches"] += 1
        if bumped:
            pain += p.bump_pain
            self.stats["bumps"] += 1
        self._keep_upright()
        if eat:
            k_food = self._food_in_reach()
            if k_food >= 0:
                e = min(1.0, e + p.food_value)
                self.food_active[k_food] = False
                self.food_timer[k_food] = p.respawn_delay
                self.stats["food_eaten"] += 1
                ate = True
                self._sync_food()
            else:
                self.stats["eat_misses"] += 1
        H, W = self.grid.shape
        cx, cy = min(max(int(self.x), 0), W - 1), min(max(int(self.y), 0), H - 1)
        on_hazard = bool(self.hazard[cy, cx])
        if on_hazard:
            pain += p.hazard_pain
            e -= p.hazard_energy
            self.stats["hazard_steps"] += 1
        waiting = ~self.food_active & self.food_respawn & (self.food_timer >= 0)
        if waiting.any():
            self.food_timer[waiting] -= 1
            back = waiting & (self.food_timer <= 0)
            if back.any():
                self.food_active[back] = True
                self._sync_food()
        fainted = False
        if e <= 0.0:
            fainted = True
            self.stats["faints"] += 1
            self.place_agent_random(log=False)
            e = p.faint_energy
            pain = max(pain, p.faint_pain)
        self.energy = min(max(e, 0.0), 1.0)
        self.pain = pain
        self.touch = touch
        self.last_action = label
        obs = self.observe()
        info = {"t": self.t, "ate": ate, "fainted": fainted, "bumped": bumped, "touched": bool(touch),
                "hurt": on_hazard, "x": self.x, "y": self.y, "heading": self.heading,
                "speed": float(np.linalg.norm(d.qvel[0:2])), "wall_force": float(peak)}
        return obs, info

    def _keep_upright(self) -> None:
        """Righting reflex of the BODY (not the brain): a tipped-over body is set upright where it is."""
        q = self.data.qpos[3:7]
        up = 1 - 2 * (q[1] * q[1] + q[2] * q[2])
        if up < math.cos(self.cfg.body.righting_tilt):
            self.stats["righted"] += 1
            self._set_pose(self.x, self.y, self.heading)

    def _food_in_reach(self) -> int:
        """Food is eaten with the MOUTH (snout tip), within v1's eat_radius."""
        on = np.nonzero(self.food_active)[0]
        if len(on) == 0:
            return -1
        nx, ny = self._nose_cells()
        d2 = (self.food_x[on] - nx) ** 2 + (self.food_y[on] - ny) ** 2
        j = int(np.argmin(d2))
        return int(on[j]) if d2[j] <= self.cfg.physics.eat_radius ** 2 else -1

    # ------------------------------------------------------------------ interventions (same API as v1)
    def _log(self, kind: str, **kw) -> None:
        self.events.append({"t": self.t, "kind": kind, **kw})

    def place_agent(self, x: float, y: float, heading: float) -> None:
        """The experimenter's hand (D05): pose set, body at rest. The agent is not told it was moved."""
        saved = (self.data.qpos.copy(), self.data.qvel.copy(), self.data.ctrl.copy())
        self._set_pose(float(x), float(y), float(heading) % (2 * math.pi))
        if self._penetrates_wall():
            self.data.qpos[:], self.data.qvel[:], self.data.ctrl[:] = saved
            mujoco.mj_forward(self.model, self.data)
            raise ValueError(f"cannot place agent inside a wall at ({x:.2f}, {y:.2f})")
        self._log("place_agent", x=self.x, y=self.y, heading=self.heading)

    def place_agent_random(self, log: bool = True) -> None:
        cells = self._safe_floor if len(self._safe_floor) else self._floor
        cx, cy = cells[int(self._rng.integers(len(cells)))]
        k = int(self._rng.integers(round(2 * math.pi / self.cfg.physics.turn_angle)))
        self._set_pose(cx + 0.5, cy + 0.5, (k * self.cfg.physics.turn_angle) % (2 * math.pi))
        if log:
            self._log("place_agent_random", x=self.x, y=self.y, heading=self.heading)

    def move_food(self, i: int, cell_x: int, cell_y: int) -> None:
        if self.grid[cell_y, cell_x] != 0:
            raise ValueError("food must be on floor")
        self.food_x[i], self.food_y[i] = cell_x + 0.5, cell_y + 0.5
        self._sync_food()
        self._log("move_food", i=i, cell=(cell_x, cell_y))

    def add_food(self, cell_x: int, cell_y: int, visible: bool = True, respawn: bool = True) -> int:
        if self.grid[cell_y, cell_x] != 0:
            raise ValueError("food must be on floor")
        self.food_x = np.append(self.food_x, cell_x + 0.5)
        self.food_y = np.append(self.food_y, cell_y + 0.5)
        self.food_active = np.append(self.food_active, True)
        self.food_visible = np.append(self.food_visible, visible)
        self.food_respawn = np.append(self.food_respawn, respawn)
        self.food_timer = np.append(self.food_timer, 0)
        if len(self.food_x) > self._n_slots:
            self._build(keep_body=True)
        else:
            self._sync_food()
        self._log("add_food", i=len(self.food_x) - 1, cell=(cell_x, cell_y), visible=visible)
        return len(self.food_x) - 1

    def remove_food(self, i: int | None = None) -> None:
        """Remove one food source (or all, i=None) for good — the probe trial."""
        idx = np.arange(len(self.food_x)) if i is None else np.array([i])
        keep = np.ones(len(self.food_x), dtype=bool)
        keep[idx] = False
        for name in ("food_x", "food_y", "food_active", "food_visible", "food_respawn", "food_timer"):
            setattr(self, name, getattr(self, name)[keep])
        self._sync_food()
        self._log("remove_food", i=i)

    def set_food_visible(self, i: int, visible: bool) -> None:
        """Hidden platform (water maze): food exists, can be eaten, but is not seen."""
        self.food_visible[i] = visible
        self._sync_food()
        self._log("set_food_visible", i=i, visible=visible)

    def set_respawn(self, delay: int) -> None:
        self.cfg.physics.respawn_delay = int(delay)
        self._log("set_respawn", delay=delay)

    def set_smell(self, on: bool) -> None:
        """WORLD_WISHES W2: smell on/off as a logged intervention."""
        self.cfg.senses.smell_enabled = bool(on)
        self._log("set_smell", on=bool(on))

    def feed(self, amount: float) -> None:
        """WORLD_WISHES W1: the experimenter feeds the rat in its home cage (energy += amount)."""
        self.energy = min(1.0, max(0.0, self.energy + float(amount)))
        self._log("feed", amount=float(amount))

    def set_cell(self, cell_x: int, cell_y: int, value: int) -> None:
        """Block (1) or open (0) a corridor, or paint a landmark (2..5). The model is recompiled; the rat's
        physical state is kept. A wall may not be dropped onto the rat's body."""
        H, W = self.grid.shape
        if not (0 < cell_x < W - 1 and 0 < cell_y < H - 1):
            raise ValueError("border walls are permanent")
        if value >= 1:
            r = self.cfg.body.body_reach / self.cfg.body.cell_size
            nx = min(max(self.x, cell_x), cell_x + 1)
            ny = min(max(self.y, cell_y), cell_y + 1)
            if (nx - self.x) ** 2 + (ny - self.y) ** 2 < r * r:
                raise ValueError("cannot wall in the agent")
        self.grid[cell_y, cell_x] = value
        self._update_floor()
        self._build(keep_body=True)
        self._log("set_cell", cell=(cell_x, cell_y), value=value)

    def swap_layout(self, config: WorldConfig | None = None, seed: int | None = None,
                    layout: Layout | None = None) -> None:
        """New maze, same organism and same body/senses. The agent keeps its energy; it is placed at random."""
        if config is not None:
            new = as_3d(config)
            new.senses, new.body, new.senses3d = self.cfg.senses, self.cfg.body, self.cfg.senses3d
            self.cfg = new
        if layout is None:
            layout = generate(self.cfg, stream(self.seed if seed is None else seed, "world.layout"))
        self.load_layout(layout, keep_body=False)
        self.place_agent_random(log=False)
        self._log("swap_layout", seed=seed)

    # ------------------------------------------------------------------ for humans (privileged views)
    def render_view(self, cam: mujoco.MjvCamera, width: int = 480, height: int = 360,
                    show_rat: bool = True) -> np.ndarray:
        """Third-person image for viewers. Needs OpenGL."""
        if self._gl is None:
            self._gl = GLView(self.model)
        opt = mujoco.MjvOption()
        opt.geomgroup[:] = VIEW_GROUPS if show_rat else EYE_GROUPS
        m = self.model
        floor = m.geom("floor").id
        plain = m.geom_matid[floor]
        m.geom_matid[floor] = m.material("floor_grid").id      # humans get floor lines; the rat's eye never does
        try:
            return self._gl.render(m, self.data, cam, opt, width, height)
        finally:
            m.geom_matid[floor] = plain

    def close(self) -> None:
        if self._gl is not None:
            self._gl.close()
            self._gl = None

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass
