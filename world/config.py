"""All world constants in one place. Changing a number here changes the organism's life — log it."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

# Actions (discrete, §3)
FORWARD, TURN_LEFT, TURN_RIGHT, EAT, STAY = range(5)
ACTIONS = ("forward", "turn_left", "turn_right", "eat", "stay")
N_ACTIONS = len(ACTIONS)

# What a vision ray can hit. Plain walls are all type 1 (D08): only landmarks carry color.
T_NONE = 0        # nothing within range
T_WALL = 1
T_LANDMARK0 = 2   # 2..5 = four landmark colors
N_LANDMARK_COLORS = 4
T_FOOD = 6
T_HAZARD = 7
N_TYPES = 8
TYPE_NAMES = ("none", "wall", "lm_red", "lm_blue", "lm_yellow", "lm_purple", "food", "hazard")


@dataclass
class Physics:
    step_size: float = 0.4          # cells per forward step
    turn_angle: float = math.pi / 6  # 30° (D09)
    body_radius: float = 0.2
    start_energy: float = 1.0
    base_decay: float = 0.001       # per step, always
    move_cost: float = 0.0005       # extra for forward
    turn_cost: float = 0.0002       # extra for turning
    food_value: float = 0.35
    eat_radius: float = 0.6
    respawn_delay: int = 300        # steps until eaten food reappears in the same place; <0 = never
    hazard_pain: float = 1.0
    hazard_energy: float = 0.01
    bump_pain: float = 0.1
    faint_energy: float = 0.3       # energy after waking from a faint
    faint_pain: float = 1.0         # fainting hurts — else waking at 0.3 would feel like relief (reward hack)


@dataclass
class Senses:
    n_rays: int = 32
    fov: float = 2 * math.pi / 3    # 120°
    max_range: float = 10.0
    smell_enabled: bool = True      # D02: every benchmark reported with and without
    smell_sigma: float = 3.0
    smell_gain: float = 0.5
    smell_noise: float = 0.02
    food_radius: float = 0.25       # visual size of food
    hazard_radius: float = 0.45     # visual size of a hazard patch


@dataclass
class WorldConfig:
    kind: str = "maze"              # "maze" | "arena"
    width: int = 15                 # cells, incl. border walls
    height: int = 15
    braid: float = 0.3              # maze: chance to open a dead end (loops make detours possible)
    obstacle_density: float = 0.12  # arena only
    n_food: int = 3
    n_hazards: int = 3
    n_landmarks: int = 6
    physics: Physics = field(default_factory=Physics)
    senses: Senses = field(default_factory=Senses)
