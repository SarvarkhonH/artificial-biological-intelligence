"""Step 0 of research/PROTOCOL_PREDICT_FIRST.md: can the place be told from the senses alone?

Random walk in the C0 maze; the world's true (cell, heading) is used ONLY as the answer key.
For each test observation, find the most similar earlier observation (vision + smell, no energy/pain/action)
and ask whether it was taken in the same place. Chance = a random earlier observation.

    python -m benchmarks.aliasing --seeds 700 701 702
"""
from __future__ import annotations

import argparse
import json
import math

import numpy as np

from common.runlog import new_run, write_json
from common.seeding import stream

TRAIN, TEST = 30_000, 5_000


def walk(seed: int):
    from benchmarks.learnability import make_world
    w = make_world("maze", seed, "train")
    L, rng = w.obs_layout, stream(seed, "aliasing.walk")
    obs = w.observe()
    X, S = [], []
    for _ in range(TRAIN + TEST):
        X.append(np.concatenate([obs[L.ray_dist], obs[L.ray_type], [obs[L.smell]]]))
        S.append((int(w.x), int(w.y), int(round(w.heading / (math.pi / 6))) % 12))
        obs, _ = w.step(int(rng.integers(0, 5)))
    return np.array(X, np.float32), np.array(S)


def measure(seed: int) -> dict:
    X, S = walk(seed)
    Xa, Sa, Xb, Sb = X[:TRAIN], S[:TRAIN], X[TRAIN:], S[TRAIN:]
    nn = np.empty(TEST, int)
    for i in range(0, TEST, 500):
        b = Xb[i:i + 500]                                   # |a-b|^2 without the (500, TRAIN, dim) array
        d = (b ** 2).sum(1)[:, None] - 2.0 * b @ Xa.T + (Xa ** 2).sum(1)[None, :]
        nn[i:i + 500] = d.argmin(1)
    rnd = stream(seed, "aliasing.chance").integers(0, TRAIN, TEST)

    def score(idx):
        cell = (Sa[idx, :2] == Sb[:, :2]).all(1)
        near = np.abs(Sa[idx, :2] - Sb[:, :2]).max(1) <= 1
        return dict(same_cell_and_heading=float((cell & (Sa[idx, 2] == Sb[:, 2])).mean()),
                    same_cell=float(cell.mean()), within_1_cell=float(near.mean()))

    return dict(seed=seed, cells_visited=int(len({tuple(s[:2]) for s in S})),
                states_visited=int(len({tuple(s) for s in S})), nearest=score(nn), chance=score(rnd))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    a = ap.parse_args()
    run = new_run("aliasing", vars(a), "")
    res = [measure(s) for s in a.seeds]
    for r in res:
        print(json.dumps(r))
    write_json(run / "results.json", res)
    print(run)


if __name__ == "__main__":
    main()
