"""What the v1 actions really do to the World v2 body (no tuning happens here — it only measures).

    python -m world3d.calibrate            # → results/world3d/calibrate/<stamp>/summary.json

1. Free space (30×30 empty box): FORWARD and TURN from rest and at steady state, coasting after a stop.
2. A random policy in default mazes: distribution of displacement per FORWARD and |Δheading| per TURN, i.e. what
   the actions are worth once walls, momentum and wheel slip are involved. v1: always exactly 0.4 cell / 30°.
"""
from __future__ import annotations

import math

import numpy as np

from common.runlog import new_run, write_json
from world.config import FORWARD, STAY, TURN_LEFT, TURN_RIGHT
from world.generate import Layout

from .config import Senses3D, World3DConfig
from .env import World3D


def _dh(a: float, b: float) -> float:
    return math.degrees((b - a + math.pi) % (2 * math.pi) - math.pi)


def free_space() -> dict:
    g = np.zeros((30, 30), np.int8)
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = 1
    w = World3D(World3DConfig(senses3d=Senses3D(obs_mode="v1")), seed=0,
                layout=Layout(g, np.zeros_like(g, bool), np.zeros((0, 2), np.int64)))
    out = {}
    w.place_agent(3.5, 15.5, 0.0)
    xs = [w.x]
    for _ in range(8):
        w.step(FORWARD)
        xs.append(w.x)
    dx = np.diff(xs)
    out["forward_from_rest_cells"] = float(dx[0])
    out["forward_steady_cells"] = float(dx[3:].mean())
    x0 = w.x
    w.step(STAY)
    out["coast_after_stop_cells"] = float(w.x - x0)
    w.step(STAY)
    for name, act in (("turn_right", TURN_RIGHT), ("turn_left", TURN_LEFT)):
        hs = [w.heading]
        for _ in range(6):
            w.step(act)
            hs.append(w.heading)
        d = [abs(_dh(a, b)) for a, b in zip(hs, hs[1:])]
        out[f"{name}_from_rest_deg"] = d[0]
        out[f"{name}_steady_deg"] = float(np.mean(d[2:]))
        h0 = w.heading
        w.step(STAY)
        out[f"{name}_coast_deg"] = abs(_dh(h0, w.heading))
        w.step(STAY)
    return out


def random_policy(seeds=(0, 1, 2, 3, 4), steps: int = 3000) -> dict:
    fwd, turn = [], []
    for seed in seeds:
        w = World3D(World3DConfig(senses3d=Senses3D(obs_mode="v1")), seed=seed)
        rng = np.random.default_rng(1000 + seed)
        for a in rng.integers(0, 5, steps):
            x0, y0, h0 = w.x, w.y, w.heading
            _, info = w.step(int(a))
            if info["fainted"]:
                continue
            if a == FORWARD:
                fwd.append(math.hypot(w.x - x0, w.y - y0))
            elif a in (TURN_LEFT, TURN_RIGHT):
                turn.append(abs(_dh(h0, w.heading)))
    pct = lambda v: {f"p{p}": float(np.percentile(v, p)) for p in (10, 25, 50, 75, 90)} | {"mean": float(np.mean(v))}
    return {"forward_cells": pct(fwd), "turn_deg": pct(turn), "n_forward": len(fwd), "n_turn": len(turn),
            "forward_blocked_frac(<0.1 cell)": float(np.mean(np.array(fwd) < 0.1))}


def main() -> None:
    res = {"free_space": free_space(), "random_policy_in_mazes": random_policy()}
    run = new_run("world3d/calibrate", {"what": "action magnitudes, World v2 body"})
    write_json(run / "summary.json", res)
    import json
    print(json.dumps(res, indent=1))
    print("run dir:", run)


if __name__ == "__main__":
    main()
