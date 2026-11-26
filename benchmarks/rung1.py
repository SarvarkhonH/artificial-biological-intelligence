"""Runner for the pre-registered rung-1 world experiment (research/PROTOCOL_RUNG1_WORLD.md).

Lives benchmark #1 `survival` exactly as benchmarks/scenarios.py does (same worlds, same seeds, same order of
random draws), but reads world.stats after every quarter of each window. For the reference agents it must give
the same numbers as `python -m benchmarks.run` (tests/test_rung1.py).

    python -m benchmarks.rung1 --arms abi_intero abi_frozen --seeds 100 101          # tuning seeds
    python -m benchmarks.rung1 --arms abi_intero --seeds 0 1 2 3 4 5 6 7 8 9 --eval --newborn   # logged evaluation run

ABI arms refuse evaluation seeds 0-9 unless --eval is given; every such run goes into
research/RESULTS_RUNG1_WORLD.md.
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time

from common.runlog import new_run, write_json
from common.seeding import stream

QUARTERS = 4
REFERENCE = ("random", "smell")


def make(arm: str, aseed: int, obs_layout, overrides: dict | None = None):
    if arm in REFERENCE:
        from benchmarks.agents import make_agent
        return make_agent(arm, aseed, obs_layout, 1)
    from abi import agent_ba, expand
    if arm in expand.MAZE_ARMS:                   # research/PROTOCOL_EXPAND.md: frozen config, no overrides
        if overrides:
            raise SystemExit("expansion arms run their committed config only; --set is not allowed")
        return expand.ExpandAgent(obs_layout, aseed, arm)
    if arm in agent_ba.ARMS:                      # deviation D3: frozen config, no overrides
        if overrides:
            raise SystemExit("D3 arms run their committed config only; --set is not allowed")
        return agent_ba.BAAgent(obs_layout, aseed, arm)
    from abi.agent import ABIAgent, Config
    return ABIAgent(obs_layout, aseed, arm, Config(**(overrides or {})))


def _live_quarters(agent, world, steps: int) -> list[dict]:
    """Same as scenarios.live(agent, world, steps) (one observe, then step), with stats read each quarter."""
    out, q = [], steps // QUARTERS
    obs = world.observe()
    for _ in range(QUARTERS):
        f0, e0, b0, h0 = (world.stats[k] for k in ("faints", "food_eaten", "bumps", "hazard_steps"))
        for _ in range(q):
            obs, _info = world.step(agent.act(obs))
        out.append(dict(faints=world.stats["faints"] - f0, food=world.stats["food_eaten"] - e0,
                        bumps=world.stats["bumps"] - b0, hazard_steps=world.stats["hazard_steps"] - h0))
    return out


def life(job) -> dict:
    arm, seed, steps, newborn, overrides = job
    from baselines.random_agent import RandomAgent
    from benchmarks.scenarios import enter, live, set_smell
    from world.config import WorldConfig
    from world.env import World
    from world.generate import generate
    t0 = time.perf_counter()
    wseed = int(stream(seed, "bench.world.1").integers(0, 2**31 - 1))
    aseed = int(stream(seed, "bench.agent.1").integers(0, 2**31 - 1))
    world = World(WorldConfig(), seed=wseed)
    agent = make(arm, aseed, world.obs_layout, overrides)
    world.set_respawn(WorldConfig().physics.respawn_delay)
    res = {"arm": arm, "seed": seed, "steps": steps}
    lays = {}
    for smell in (True, False):
        tag = "on" if smell else "off"
        lays[tag] = lay = generate(WorldConfig(), stream(seed, f"bench.1.layout.{tag}"))
        set_smell(world, smell)
        enter(world, lay)
        quarters = _live_quarters(agent, world, steps)
        rw = World(WorldConfig(), seed=seed, layout=lay.copy())
        rw.cfg.senses.smell_enabled = smell
        live(RandomAgent(seed), rw, steps)
        res[tag] = dict(quarters=quarters, faints=sum(q["faints"] for q in quarters),
                        food=sum(q["food"] for q in quarters),
                        random_faints=rw.stats["faints"], random_food=rw.stats["food_eaten"])
        if hasattr(agent, "report"):
            res[tag]["report"] = agent.report()
    if newborn:
        # S4 control: a NEWBORN of the same arm and wiring seed, put straight into the window-2 layout, smell off
        w2 = World(WorldConfig(), seed=wseed)
        nb = make(arm, aseed, w2.obs_layout, overrides)
        w2.set_respawn(WorldConfig().physics.respawn_delay)
        set_smell(w2, False)
        enter(w2, lays["off"])
        res["newborn_off"] = dict(quarters=_live_quarters(nb, w2, steps))
    res["wall_s"] = time.perf_counter() - t0
    return res


def rates(r: dict) -> dict:
    k = 1000 / r["steps"]
    kq = 1000 / (r["steps"] // QUARTERS)
    out = {}
    for tag in ("on", "off"):
        out[f"faints_per_1k_{tag}"] = r[tag]["faints"] * k
        out[f"food_per_1k_{tag}"] = r[tag]["food"] * k
        out[f"random_faints_per_1k_{tag}"] = r[tag]["random_faints"] * k
        out[f"faints_q_{tag}"] = [q["faints"] * kq for q in r[tag]["quarters"]]
        out[f"food_q_{tag}"] = [q["food"] * kq for q in r[tag]["quarters"]]
    if "newborn_off" in r:
        out["newborn_faints_q_off"] = [q["faints"] * kq for q in r["newborn_off"]["quarters"]]
        out["newborn_food_q_off"] = [q["food"] * kq for q in r["newborn_off"]["quarters"]]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", nargs="+", required=True)
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--steps", type=int, default=20_000)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--newborn", action="store_true", help="also run the S4 newborn control")
    ap.add_argument("--eval", action="store_true", help="allow ABI arms on evaluation seeds 0-9 (logged runs only)")
    ap.add_argument("--tag", default="")
    ap.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE",
                    help="override abi.agent.Config fields (tuning seeds only)")
    a = ap.parse_args()
    overrides = {k: (int(v) if k in ("step_ms", "n_per", "n_scalar", "n_motor", "n_inh") else float(v))
                 for k, v in (kv.split("=") for kv in a.set)}
    abi_arms = [x for x in a.arms if x not in REFERENCE]
    if abi_arms and any(0 <= s <= 9 for s in a.seeds) and not a.eval:
        raise SystemExit("ABI arms on evaluation seeds 0-9 need --eval (protocol: tune on seeds 100-109 only)")
    if overrides and any(0 <= s <= 9 for s in a.seeds):
        raise SystemExit("evaluation seeds run the committed Config only; --set is for tuning seeds")
    if a.workers > 2:
        raise SystemExit("at most 2 worker processes (repository rule 6)")
    jobs = [(arm, s, a.steps, a.newborn and arm not in REFERENCE, overrides) for arm in a.arms for s in a.seeds]
    run = new_run("rung1_world", vars(a), a.tag)
    with mp.Pool(min(a.workers, len(jobs))) as pool:
        res = []
        for r in pool.imap_unordered(life, jobs):
            r["rates"] = rates(r)
            res.append(r)
            m = r["rates"]
            fq = " ".join(f"{x:.1f}" for x in m["faints_q_on"])
            rep = r["off"].get("report")
            extra = (f"  w {rep['w_mean']:.2f} max {rep['w_frac_at_max']:.2f} acts {rep['actions']} "
                     f"Hz {rep['energy']['rate_hz_per_neuron']:.1f} mot/step {rep['motor_spikes_per_step']:.1f} win {rep['winner_share']:.2f}") if rep else ""
            print(f"{r['arm']:13s} seed {r['seed']:3d}  faints/1k on {m['faints_per_1k_on']:.2f} "
                  f"(random {m['random_faints_per_1k_on']:.2f})  food/1k on {m['food_per_1k_on']:.2f}  "
                  f"off {m['faints_per_1k_off']:.2f}  quarters on [{fq}]{extra}  ({r['wall_s']:.0f}s)", flush=True)
    res.sort(key=lambda r: (r["arm"], r["seed"]))
    write_json(run / "results.json", res)
    print(run)


if __name__ == "__main__":
    main()
