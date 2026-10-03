"""Smoke run: the v1 brains (unchanged organism/ code) live in World v2 through the ObsLayout adapter.

    python -m world3d.live --steps 3000 --seeds 0 1      # → results/world3d/live/<stamp>/summary.json

This shows that the brains RUN in the 3D world and what a step costs. It is NOT a learning result: a few
thousand steps on 2 seeds says nothing about competence (CLAUDE.md rule 3 needs ≥ 5 seeds and baselines).
"""
from __future__ import annotations

import argparse

import numpy as np

from common.runlog import new_run, write_json

from .adapter import live, make_brain
from .config import Senses3D, World3DConfig
from .env import World3D

ARMS = {"random": "v1", "graph_mind": "v1", "brain_v1": "body"}     # brain → obs_mode it gets


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=3000)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1])
    args = ap.parse_args()
    rows = []
    for brain, mode in ARMS.items():
        for seed in args.seeds:
            world = World3D(World3DConfig(senses3d=Senses3D(obs_mode=mode)), seed=seed)
            agent = make_brain(brain, world, seed)
            out = live(world, agent, args.steps)
            row = {"brain": brain, "obs_mode": mode, "seed": seed, **out}
            rows.append(row)
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()
                   if k in ("brain", "seed", "obs_size", "faints_per_1k", "food_per_1k", "bumps", "steps_per_s",
                            "world_ms_per_step", "agent_ms_per_step")}, flush=True)
    summary = {}
    for brain in ARMS:
        r = [x for x in rows if x["brain"] == brain]
        summary[brain] = {k: float(np.mean([x[k] for x in r])) for k in
                          ("faints_per_1k", "food_per_1k", "steps_per_s", "world_ms_per_step", "agent_ms_per_step")}
    run = new_run("world3d/live", {"steps": args.steps, "seeds": args.seeds, "arms": ARMS})
    write_json(run / "summary.json", {"per_run": rows, "mean": summary,
                                      "note": "smoke run, not a learning claim (2 seeds, short lives)"})
    print("run dir:", run)


if __name__ == "__main__":
    main()
