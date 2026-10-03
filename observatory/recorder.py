"""Mind Observatory — the life recorder (D13).

Records every step of one life, from birth. It only OBSERVES: nothing here is ever fed back to the agent.

    rec = LifeRecorder(run_dir / "life", world)
    rec.step(obs, action, info, brain={"pred_error": 0.31, "value": -0.2})   # brain dict optional
    rec.birthday(age, state_dict)   # brain snapshot at fixed ages
    rec.close()

On disk: life/chunk_000000.npz, chunk_000001.npz, ... (CHUNK steps each), life/layout_*.npz for every
layout the organism lived in, life/events.json (interventions), life/birthdays/age_<n>.pt.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from world.config import N_TYPES
from world.env import World

BIRTHDAYS = (1_000, 10_000, 100_000, 1_000_000, 10_000_000)
EV_ATE, EV_FAINTED, EV_BUMPED, EV_HURT = 1, 2, 4, 8


class LifeRecorder:
    def __init__(self, path: Path, world: World, chunk: int = 10_000):
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)
        self.world = world
        self.chunk = chunk
        # continue numbering if this life was recorded before (resumed after a reboot)
        self.n_chunks = len(list(self.path.glob("chunk_*.npz")))
        self._layout_id = len(list(self.path.glob("layout_*.npz"))) - 1
        self._last_grid: np.ndarray | None = None
        self._reset_buffers()
        if self._layout_id >= 0:
            self._last_grid = np.load(self.path / f"layout_{self._layout_id:04d}.npz")["grid"]
        self._save_layout_if_changed()

    def _reset_buffers(self) -> None:
        self.buf: dict[str, list] = {k: [] for k in (
            # body (what the organism itself senses and does)
            "t", "action", "energy", "pain", "touch", "smell", "ray_type", "ray_dist",
            # world (privileged — humans only)
            "x", "y", "heading", "events", "layout_id")}
        self.brain: dict[str, list] = {}

    def _save_layout_if_changed(self) -> None:
        g = self.world.grid
        if self._last_grid is None or g.shape != self._last_grid.shape or not np.array_equal(g, self._last_grid):
            self._layout_id += 1
            self._last_grid = g.copy()
            np.savez_compressed(self.path / f"layout_{self._layout_id:04d}.npz", grid=g,
                                hazard=self.world.hazard, food_x=self.world.food_x, food_y=self.world.food_y,
                                t=self.world.t)

    def step(self, obs: np.ndarray, action: int, info: dict, brain: dict | None = None) -> None:
        L = self.world.obs_layout
        b = self.buf
        self._save_layout_if_changed()
        b["t"].append(info["t"])
        b["action"].append(action)
        b["energy"].append(obs[L.energy])
        b["pain"].append(obs[L.pain])
        b["touch"].append(obs[L.touch])
        b["smell"].append(obs[L.smell])
        b["ray_type"].append(obs[L.ray_type].reshape(-1, N_TYPES).argmax(1))
        b["ray_dist"].append(obs[L.ray_dist])
        b["x"].append(info["x"])
        b["y"].append(info["y"])
        b["heading"].append(info["heading"])
        b["events"].append(EV_ATE * info["ate"] | EV_FAINTED * info["fainted"]
                           | EV_BUMPED * info["bumped"] | EV_HURT * info["hurt"])
        b["layout_id"].append(self._layout_id)
        if brain:
            n = len(b["t"]) - 1
            for k, v in brain.items():
                col = self.brain.setdefault(k, [])
                col.extend([np.nan] * (n - len(col)))
                col.append(v)
        if len(b["t"]) >= self.chunk:
            self.flush()

    def flush(self) -> None:
        b = self.buf
        if not b["t"]:
            return
        arrays = {
            "t": np.asarray(b["t"], np.int64), "action": np.asarray(b["action"], np.int8),
            "energy": np.asarray(b["energy"], np.float16), "pain": np.asarray(b["pain"], np.float16),
            "touch": np.asarray(b["touch"], np.bool_), "smell": np.asarray(b["smell"], np.float16),
            "ray_type": np.asarray(b["ray_type"], np.int8), "ray_dist": np.asarray(b["ray_dist"], np.float16),
            "x": np.asarray(b["x"], np.float32), "y": np.asarray(b["y"], np.float32),
            "heading": np.asarray(b["heading"], np.float32), "events": np.asarray(b["events"], np.int8),
            "layout_id": np.asarray(b["layout_id"], np.int32),
        }
        n = len(b["t"])
        for k, col in self.brain.items():
            arrays["brain_" + k] = np.asarray(col + [np.nan] * (n - len(col)), np.float32)
        np.savez_compressed(self.path / f"chunk_{self.n_chunks:06d}.npz", **arrays)
        self.n_chunks += 1
        self._reset_buffers()

    def birthday(self, age: int, state: dict) -> None:
        import torch
        d = self.path / "birthdays"
        d.mkdir(exist_ok=True)
        torch.save(state, d / f"age_{age}.pt")

    def close(self) -> None:
        self.flush()
        (self.path / "events.json").write_text(json.dumps(self.world.events, indent=1), encoding="utf-8")


def load_life(path: Path) -> dict[str, np.ndarray]:
    """Concatenate every chunk of a recorded life into one dict of arrays."""
    chunks = sorted(Path(path).glob("chunk_*.npz"))
    if not chunks:
        raise FileNotFoundError(f"no chunks in {path}")
    parts = [dict(np.load(c)) for c in chunks]
    keys = set().union(*parts)
    out = {}
    for k in keys:
        cols = [p[k] if k in p else np.full(len(p["t"]), np.nan, np.float32) for p in parts]
        out[k] = np.concatenate(cols)
    return out
