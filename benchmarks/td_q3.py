"""Q3 of research/PROTOCOL_TD_CRITIC.md: ABI (exd_intero) with the critic's TD error as its dopamine.

Same harness as Q2 (benchmarks/learnability.py): train online in the `train` world, then evaluate a copy with
plasticity and critic OFF in the separate `eval` world for EVAL_STEPS. ABI keeps its own motor noise (no epsilon).

Allowed since Q1 passed under deviation D1 (RESULTS_TD_CRITIC.md). The life length B is the owner's choice.

    python -m benchmarks.td_q3 smoke                 # seed 900, 2 000 steps: crash and speed only
    python -m benchmarks.td_q3 run --steps B         # seeds 600-609, arms td_intero exd_intero exd_frozen
    python -m benchmarks.td_q3 run --steps 500000 --seeds 600 601 602 603     # one Kaggle part
"""
from __future__ import annotations

import argparse
from dataclasses import replace
import multiprocessing as mp
import time

import numpy as np

from common.runlog import new_run, write_json

ARMS = ("td_intero", "exd_intero", "exd_frozen")
SEEDS = list(range(600, 610))
WORKERS, EVAL_STEPS = 2, 50_000


def make(arm: str, seed: int, L):
    """td_intero = exd_intero whose dopamine is delta of abi.td_critic.TDCritic on ABI's own recoded observation."""
    from abi.expand import ExpandAgent
    from abi.td_critic import TDCritic
    from baselines.standard_learners import encode
    ag = ExpandAgent(L, seed, "exd_frozen" if arm == "exd_frozen" else "exd_intero")
    if arm != "td_intero":
        return ag
    ag.critic, ag.critic_on, ag._obs = TDCritic(L.size), True, None
    raw_dopamine, act = ag._dopamine, ag.act

    def _dopamine(energy, pain):
        r = raw_dopamine(energy, pain)                    # raw interoceptive signal (logged by source as before)
        return ag.critic.step(encode(ag._obs, L), r, learn=ag.critic_on)

    def _act(obs):
        ag._obs = obs
        return act(obs)

    ag._dopamine, ag.act = _dopamine, _act
    return ag


def freeze(ag):
    """In place, after training: plasticity and critic off, learned weights kept. B+A acts only in LEARNING arms,
    so the arm is renamed. (A deepcopy is NOT used: the agent's net.run is a closure over the original network,
    so a copy would still run, and train, the original - found by the smoke test.)"""
    from abi.net import MODE_NONE
    ag.net.p = replace(ag.net.p, mode=MODE_NONE)
    ag.arm = "exd_frozen"
    if hasattr(ag, "critic"):
        ag.critic_on = False
    return ag


def job(j: dict) -> dict:
    from benchmarks.learnability import make_world, rates
    t0 = time.perf_counter()
    arm, seed, steps = j["arm"], j["seed"], j["steps"]
    w = make_world("maze", seed, "train")
    ag = make(arm, seed, w.obs_layout)
    obs = w.observe()
    for _ in range(steps):
        obs, _info = w.step(ag.act(obs))
    online = rates(w.stats, steps)
    report = ag.report()
    ev = make_world("maze", seed, "eval")
    w_before = ag.net.w.copy()
    fz = freeze(ag)
    obs = ev.observe()
    for _ in range(EVAL_STEPS):
        obs, _info = ev.step(fz.act(obs))
    assert np.array_equal(w_before, ag.net.w), "weights changed during evaluation"
    out = dict(j, online=online, eval=rates(ev.stats, EVAL_STEPS), report=report, wall_s=time.perf_counter() - t0)
    if hasattr(ag, "critic"):
        out["critic_v_norm"] = float(np.linalg.norm(ag.critic.v))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("smoke", "run"))
    ap.add_argument("--steps", type=int, default=0)
    ap.add_argument("--seeds", type=int, nargs="+", default=SEEDS,
                    help="a part of 600-609 (Kaggle's 12-hour sessions); parts are merged and checked afterwards")
    a = ap.parse_args()
    if a.stage == "smoke":
        jobs = [dict(arm=arm, seed=900, steps=2_000) for arm in ARMS]
    else:                                     # Q1 passed under deviation D1 (RESULTS_TD_CRITIC.md)
        if a.steps <= 0:
            raise SystemExit("give --steps: the life length is the owner's choice (PROTOCOL_TD_CRITIC.md)")
        root = __import__("common.runlog", fromlist=["RESULTS"]).RESULTS / "td_q3_run"
        if root.exists() and any(root.glob("*/results.json")):
            raise SystemExit("Q3 already ran: seeds 600-609 are run once")
        if not set(a.seeds) <= set(SEEDS):
            raise SystemExit("Q3 seeds are 600-609 only")
        # longest jobs first, so the two workers finish together
        jobs = [dict(arm=arm, seed=s, steps=a.steps) for arm in ARMS for s in a.seeds]
    run = new_run(f"td_q3_{a.stage}", vars(a), "")
    res = []
    with mp.Pool(WORKERS) as pool:
        for r in pool.imap_unordered(job, jobs):
            res.append(r)
            print(f"{r['arm']} seed {r['seed']}: online {r['online']}  eval {r['eval']}  ({r['wall_s']:.0f}s)", flush=True)
            write_json(run / "results.json", res)
    print(run)


if __name__ == "__main__":
    main()
