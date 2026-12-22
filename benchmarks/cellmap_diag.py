"""Diagnostic for abi/cellmap.py using the WORLD'S TRUTH as an answer key (never part of the agent).

    PYTHONPATH=. python -m benchmarks.cellmap_diag --seeds 900 901

After phase A (20 000 food-free steps): how much of the true floor is in the global map, how many of the map's
cells sit on a true floor cell, how many joins were accepted and how many were wrong.
The global frame -> world fit (one quarter-turn + integer shift) is the majority vote over samples
(agent's global cell, true cell) taken right after act() and before world.step(), while the life is joined.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter

from abi.cellmap import CellMapAgent
from abi.mapper import OPEN, BLOCKED, DIRS, rot
from benchmarks.learnability import make_world
from benchmarks.tolman0 import PHASE_A, food_off


def diag(seed: int, steps: int = PHASE_A) -> dict:
    w = make_world("maze", seed, "train")
    food_off(w)
    ag = CellMapAgent(w.obs_layout, seed)
    obs = w.observe()
    samples, starts, life = [], {}, 0
    joined_steps = 0
    for _ in range(steps):
        a = ag.act(obs)
        if ag.life_id != life:                                  # a new life: the world is at its start cell now
            life = ag.life_id
            starts[life] = (int(w.x), int(w.y))
        if ag.joined:
            joined_steps += 1
            samples.append((ag.mcell(), (int(w.x), int(w.y))))
        obs, _ = w.step(a)
    votes = Counter()
    for m, t in samples:
        for q in range(4):
            r = rot(m, q)
            votes[(q, t[0] - r[0], t[1] - r[1])] += 1
    (q, sx, sy), n_ok = votes.most_common(1)[0]
    f = lambda c: (rot(c, q)[0] + sx, rot(c, q)[1] + sy)
    H, W = w.grid.shape
    floor = {(int(x), int(y)) for x, y in w._floor}
    cells = [f(c) for c in ag.G.edge]
    on_floor = sum(c in floor for c in cells)
    link_ok = link_n = 0
    for c, e in ag.G.edge.items():
        tc = f(c)
        for d in range(4):
            if e[d] in (OPEN, BLOCKED):
                dd = rot(DIRS[d], q)
                n = (tc[0] + dd[0], tc[1] + dd[1])
                truth = OPEN if (tc in floor and n in floor) else BLOCKED
                link_n += 1
                link_ok += int(truth == e[d])
    wrong = []
    for j in ag.join_log:                                       # the piece's origin is that life's start cell
        if f(j["t"]) != starts.get(j["life"]):
            wrong.append(j)
    rep = ag.report()
    return dict(seed=seed, coverage=len(set(cells) & floor) / len(floor), cells=len(cells),
                cells_on_floor=on_floor / max(len(cells), 1), sample_consistency=n_ok / max(len(samples), 1),
                joined_step_frac=joined_steps / steps, links_known=link_n, links_right=link_ok / max(link_n, 1),
                joins=len(ag.join_log), joins_wrong=len(wrong),
                join_kinds=dict(Counter(j["how"] + "/" + j["kind"] for j in ag.join_log)),
                wrong=wrong, report=rep)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[900, 901])
    a = ap.parse_args()
    for s in a.seeds:
        assert 900 <= s <= 909, "development seeds only"
        print(json.dumps(diag(s)), flush=True)
