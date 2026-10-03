"""World v2 constants (D22). The v1 constants (metabolism, ray senses, smell, layout) are REUSED unchanged.

`World3DConfig` IS a `world.config.WorldConfig` (subclass), so the same layout generator, the same seed streams
and the same metabolism numbers apply. Only the body and the extra senses are new.
Units: the v1 grid cell is the unit the organism-facing numbers use (ray distance, smell sigma, eat radius);
MuJoCo works in metres, `Body3D.cell_size` metres per cell.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from world.config import WorldConfig


@dataclass
class Body3D:
    """A differential-drive "rat-bot" (DECISIONS D29): a round collision shell (sphere) carrying a rat-shaped visual,
    two driven wheels, a front caster (3-point stance), a raised rear caster and splayed feet that only stop
    tipping. Locomotion is GIVEN by the body (wheels), not learned."""
    cell_size: float = 0.25          # metres per v1 grid cell (a 25 cm alley for a ~20 cm body)
    wall_height: float = 0.15        # metres; above the eye, so the rat cannot see over walls
    timestep: float = 0.005          # physics step, seconds
    control_dt: float = 0.2          # one discrete action holds its motor command this long (40 substeps)
    wheel_radius: float = 0.02
    track: float = 0.05              # distance between the wheels
    wheel_kv: float = 0.01           # velocity-servo gain (N·m per rad/s): the "muscle". 0.004 was too soft for the
                                     # body's yaw inertia (turns from rest 23°); 0.01 gives 29-30° (sweep 2026-10-03)
    wheel_torque: float = 0.04       # max wheel torque (N·m): the muscle's strength
    friction: float = 1.0            # wheel–floor sliding friction (wheels can slip)
    wall_friction: float = 0.15      # fur on a smooth wall: the body slides along walls
    wheel_armature: float = 0.00002  # reflected rotor inertia of the wheel motors (kg·m²), like a gearbox
    ballast_mass: float = 0.05       # kg, low and ahead of the axle: centre of mass over the front caster
    rear_caster_lift: float = 0.002  # m; the rear caster only catches a backward tip
    # Calibration: wheel speed targets are set so that, in free space, a held FORWARD moves v1's step_size and a
    # TURN rotates v1's turn_angle per action at steady state. The gains correct for servo lag (measured by
    # `python -m world3d.calibrate`, see RESEARCH_LOG 2026-10-03 World3D entry). Measured at 1.0: no correction
    # needed (steady 0.40 cell / 30°); from rest an action does less (servo lag) — that is the physics, not a bug.
    forward_gain: float = 1.0
    turn_gain: float = 1.0
    eye_x: float = 0.042             # eye position in the body frame (m, forward of the wheel axle)
    eye_z: float = 0.047             # eye height above the floor (m)
    nose_x: float = 0.06             # snout tip: smell is sampled here, food is eaten here
    nose_z: float = 0.035
    body_reach: float = 0.06         # radius of the round collision footprint (m): turning in place is never
                                     # blocked by geometry, only by wall friction (DECISIONS D29)
    touch_force: float = 0.02        # N of skin contact force that counts as touch
    bump_force: float = 3.0          # N of skin contact force that hurts (a bump), ≈0.9 body weights. Measured
                                     # 2026-10-03 (random agent, 3 seeds × 3000 steps, final body): a blocked FORWARD
                                     # pushes ≥ 3.7 N (5th pct; 99.8% ≥ 3 N), turning against a wall scrapes 1.0 N
                                     # median (2.0 N p90; 1.8% of turns exceed 3 N). v1: every blocked FORWARD hurts.
    whisker_len: float = 0.3         # cells (7.5 cm)
    whisker_angles: tuple = (-80.0, -45.0, -15.0, 15.0, 45.0, 80.0)  # degrees, + = to the rat's RIGHT
    righting_tilt: float = 1.0       # rad; if the body tips over more than this it is set upright (logged)


@dataclass
class Senses3D:
    obs_mode: str = "full"           # "v1": exactly v1's ObsLayout vector (rays + smell + touch + energy + pain +
                                     #       efference) — v1 brains run unchanged
                                     # "body": v1 + whiskers + proprioception + motor efference copy
                                     # "full": body + egocentric camera pixels
    camera_w: int = 32               # egocentric camera, low acuity like a rat's (~1-2 cycles/degree)
    camera_h: int = 16
    camera_backend: str = "auto"     # "gl" (MuJoCo offscreen OpenGL) | "raycast" (mj_multiRay, no GL) | "auto"
    proprio_clip: float = 3.0


@dataclass
class World3DConfig(WorldConfig):
    body: Body3D = field(default_factory=Body3D)
    senses3d: Senses3D = field(default_factory=Senses3D)

    @property
    def substeps(self) -> int:
        return max(1, int(round(self.body.control_dt / self.body.timestep)))

    @property
    def v_forward(self) -> float:
        """Nominal forward speed (m/s) so that one FORWARD ≈ v1's step_size at steady state."""
        return self.physics.step_size * self.body.cell_size / self.body.control_dt

    @property
    def yaw_rate(self) -> float:
        """Nominal yaw rate (rad/s) so that one TURN ≈ v1's turn_angle at steady state."""
        return self.physics.turn_angle / self.body.control_dt

    @property
    def camera_fovy(self) -> float:
        """Vertical fov (degrees) that gives the v1 horizontal fov at the camera's aspect ratio."""
        aspect = self.senses3d.camera_w / self.senses3d.camera_h
        return math.degrees(2 * math.atan(math.tan(self.senses.fov / 2) / aspect))


def as_3d(config: WorldConfig | None) -> World3DConfig:
    """Accept a plain v1 WorldConfig too: copy its fields, add default body and senses."""
    if config is None:
        return World3DConfig()
    if isinstance(config, World3DConfig):
        return config
    return World3DConfig(kind=config.kind, width=config.width, height=config.height, braid=config.braid,
                         obstacle_density=config.obstacle_density, n_food=config.n_food,
                         n_hazards=config.n_hazards, n_landmarks=config.n_landmarks,
                         physics=config.physics, senses=config.senses)
