"""World v2 speed, measured honestly next to v1 in the same process (same CPU load). Agent cost excluded.

    python -m world3d.speed                     # → results/world3d/speed/<stamp>/summary.json

Cases: obs modes v1 (rays only), body (+whiskers, proprio), full (+camera, GL and no-GL raycast camera),
on the default 15×15 maze and a 31×31 maze; plus raw MuJoCo (40 substeps, no senses) as the physics floor.
"""
from __future__ import annotations

import argparse
import os
import time

import mujoco
import numpy as np

from common.runlog import new_run, write_json
from world.config import WorldConfig
from world.env import World

from .config import Senses3D, World3DConfig
from .env import World3D


def _cfg(width: int, mode: str, backend: str = "auto") -> World3DConfig:
    extra = {} if width == 15 else dict(n_food=6, n_hazards=6)
    return World3DConfig(width=width, height=width, senses3d=Senses3D(obs_mode=mode, camera_backend=backend), **extra)


def measure_3d(cfg: World3DConfig, steps: int, repeats: int) -> tuple[list[float], dict]:
    acts = np.random.default_rng(0).integers(0, 5, steps)
    out, last = [], {}
    for r in range(repeats):
        w = World3D(cfg, seed=r)
        w.observe()                                   # GL context and first render outside the timing
        t = time.perf_counter()
        for a in acts:
            w.step(int(a))
        out.append(steps / (time.perf_counter() - t))
        last = dict(w.stats, camera_backend=w.camera_backend, ngeom=int(w.model.ngeom))
        w.close()
    return out, last


def measure_physics_only(cfg: World3DConfig, steps: int) -> float:
    w = World3D(cfg, seed=0)
    m, d = w.model, w.data
    n = cfg.substeps
    t = time.perf_counter()
    for _ in range(steps):
        mujoco.mj_step(m, d, nstep=n)
    return steps / (time.perf_counter() - t)


def measure_v1(width: int, steps: int, repeats: int) -> list[float]:
    cfg = WorldConfig() if width == 15 else WorldConfig(width=width, height=width, n_food=6, n_hazards=6)
    acts = np.random.default_rng(0).integers(0, 5, steps)
    out = []
    for r in range(repeats):
        w = World(cfg, seed=r)
        t = time.perf_counter()
        for a in acts:
            w.step(a)
        out.append(steps / (time.perf_counter() - t))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=3000)
    ap.add_argument("--repeats", type=int, default=3)
    args = ap.parse_args()
    res: dict[str, dict] = {}
    for width in (15, 31):
        v1 = measure_v1(width, 20 * args.steps, args.repeats)
        res[f"v1_world_maze{width}"] = {"runs": v1, "median": float(np.median(v1))}
        phys = measure_physics_only(_cfg(width, "v1"), args.steps)
        res[f"3d_physics_only_maze{width}"] = {"runs": [phys], "median": phys}
        for mode, backend in (("v1", "auto"), ("body", "auto"), ("full", "gl"), ("full", "raycast")):
            runs, last = measure_3d(_cfg(width, mode, backend), args.steps, args.repeats)
            key = f"3d_{mode}{'_' + backend if mode == 'full' else ''}_maze{width}"
            res[key] = {"runs": runs, "median": float(np.median(runs)), "min": float(min(runs)), **last}
            print(f"{key:28s} median {np.median(runs):7.0f} steps/s", flush=True)
        print(f"{'v1_world_maze' + str(width):28s} median {np.median(v1):7.0f} steps/s   "
              f"physics-only {phys:6.0f} actions/s", flush=True)
    meta = {"steps": args.steps, "repeats": args.repeats, "cpu_count": os.cpu_count(),
            "note": "CPU shared with other experiments during the measurement; numbers are a lower bound"}
    run = new_run("world3d/speed", meta)
    write_json(run / "summary.json", {"meta": meta, "results": res})
    print("run dir:", run)


if __name__ == "__main__":
    main()
