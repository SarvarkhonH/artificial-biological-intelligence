"""Diagnostic for the registration of lattice maps (abi/mapper.py). NOT part of the creature: it uses the world's
true position as an answer key, to measure (1) how often an accepted registration was right (true quarter turn,
true offset within 0.25 cells) and (2) what share of the places of the unified map lie within 0.45 cells of truth.

    python -m benchmarks.tolman0_reg_diag --seeds 900 901 ...     # development seeds only (900-909)
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import abi.mapper as M
from benchmarks.learnability import make_world
from benchmarks.tolman0 import PHASE_A, PHASE_B, food_off, food_on


def fit(samples):
    """samples [(pos, x, y)] of one piece -> (q, origin) with world = rot(0.4 * pos, q) + origin, or None.
    Median origin; accepted when at least 90% of the samples agree with it exactly (a piece spoiled by a false
    exact join has no single true frame and gets None)."""
    if len({s[0] for s in samples}) < 2:
        return None
    P, T = np.array([s[0] for s in samples], float) * M.STEP, np.array([s[1:] for s in samples])
    best = None
    for q in range(4):
        R = np.array([M.rot(tuple(p), q) for p in P])
        o = np.median(T - R, axis=0)
        share = float((np.abs(T - R - o).max(1) < 1e-6).mean())
        if best is None or share > best[0]:
            best = (share, q, o)
    return (best[1], best[2]) if best[0] >= 0.9 else None


def group_to_world(fr, qk, truth, x):
    """Cell x of a group's frame -> world, through piece fr that sat at qk = (gq, gk) in that group."""
    c = M.rot((x[0] - qk[1][0], x[1] - qk[1][1]), -qk[0])
    q, o = truth[fr]
    r = M.rot(c, q)
    return np.array([r[0] + o[0], r[1] + o[1]])


def event_ok(ev, truth):
    if ev["a"] not in truth or ev["b"] not in truth:
        return None
    for xb in ((0, 0), (1, 0), (0, 1)):
        xa = M.rot(xb, ev["q"])
        xa = (xa[0] + ev["k"][0], xa[1] + ev["k"][1])
        if np.abs(group_to_world(ev["a"], ev["a_qk"], truth, xa) - group_to_world(ev["b"], ev["b_qk"], truth, xb)).max() > 0.25:
            return False
    return True


def job(seed: int, log_all: bool = False) -> dict:
    assert 900 <= seed <= 909, "development seeds only"
    w = make_world("maze", seed, "train")
    food_off(w)
    ag = M.MapAgent(w.obs_layout, seed)
    samples, attempts = {}, []
    if log_all:                                           # every tried overlay, for choosing the thresholds
        orig = ag._register

        def spy():
            A = ag.cur.g
            for B in {id(f.g): f.g for f in ag.frags if f.g is not A}.values():
                r = M.register(A.V, B.V)
                attempts.append(dict(r, a=ag.cur, a_qk=(ag.cur.gq, ag.cur.gk), b=B.members[0],
                                     b_qk=(B.members[0].gq, B.members[0].gk)))
            orig()
        ag._register = spy
    obs = w.observe()
    out = dict(seed=seed)
    for t in range(PHASE_A + PHASE_B):
        if t == PHASE_A:
            out["after_A"] = ag.report()
            food_on(w)
            w.place_agent_random(log=False)
            ag.picked_up()
            f0 = w.stats["food_eaten"]
            obs = w.observe()
        a = ag.act(obs)
        if ag.aligned:                                    # after act(): the creature's pos is the world's now
            samples.setdefault(ag.cur, []).append((ag.pos, w.x, w.y))
        obs, _ = w.step(a)
    out["food_B"] = w.stats["food_eaten"] - f0
    truth = {f: v for f, s in samples.items() if (v := fit(s)) is not None}
    ok = [event_ok(e, truth) for e in ag.reg_events]
    out["reg"] = dict(accepted=len(ok), correct=ok.count(True), wrong=ok.count(False), unknown=ok.count(None))
    out["stats"] = ag.stats
    # the unified map: the group with most places; frame fixed by its best-known piece
    groups = {id(f.g): f.g for f in ag.frags}.values()
    G = max(groups, key=lambda g: sum(len(f.edge) for f in g.members if f in ag.frags))
    mem = [f for f in G.members if f in ag.frags]
    known = [f for f in mem if f in truth]
    ref = max(known, key=lambda f: len(samples[f]))
    good = tot = 0
    for f in known:
        for n in f.edge:
            g = f.to_group((n[0] * M.STEP, n[1] * M.STEP))
            pred = group_to_world(ref, (ref.gq, ref.gk), truth, g)
            q, o = truth[f]
            tr = np.array(M.rot((n[0] * M.STEP, n[1] * M.STEP), q)) + o
            good += int(np.abs(pred - tr).max() <= 0.45)
            tot += 1
    all_places = sum(len(f.edge) for f in ag.frags)
    out["unified"] = dict(pieces=len(mem), pieces_all=len(ag.frags), groups=len(groups), places=tot,
                          places_unverifiable=sum(len(f.edge) for f in mem if f not in truth),
                          share_of_all_places=round(tot / max(all_places, 1), 3),
                          within_045=round(good / max(tot, 1), 4))
    if log_all:
        out["attempts"] = [dict(ok=event_ok(e, truth), agree=e["agree"], conflict=e["conflict"],
                                margin=e["score"] - e["second"]) for e in attempts]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=list(range(900, 910)))
    ap.add_argument("--attempts", default="")
    a = ap.parse_args()
    att = []
    for s in a.seeds:
        r = job(s, bool(a.attempts))
        att += r.pop("attempts", [])
        print(json.dumps(r), flush=True)
    if a.attempts:
        json.dump(att, open(a.attempts, "w"))


if __name__ == "__main__":
    main()
