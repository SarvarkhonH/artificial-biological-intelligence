"""Step 0 of research/PROTOCOL_INNATE_PRIOR.md (8fdbc4c): does a taxis-only reflex beat random in the C0 world?

Same world, layouts and set-up as the random agent inside benchmarks/maze_signal.life (condition C0), so the random
numbers must equal C0's `random_faints`. Variants of baselines.smell_reflex.SmellReflexAgent via constructor
arguments only:
    V1 taxis only : reach=0 (no eat-on-reach), drop=1e9 (no chemotaxis), wall=0 (no wall turning)
    V2 full reflex: defaults
Decision rule (registered): V1 faints/1k (window on) < random on >= 7/10 seeds -> steps 1-3 run; else stop.

    python -m benchmarks.innate_step0
"""
from __future__ import annotations

import json

from baselines.random_agent import RandomAgent
from baselines.smell_reflex import SmellReflexAgent
from benchmarks import maze_signal as ms
from benchmarks.scenarios import live
from common.runlog import new_run, write_json
from world.env import World

SEEDS = range(100, 110)
STEPS = 20_000
VARIANTS = {
    "random": lambda L, s: RandomAgent(s),
    "V1_taxis": lambda L, s: SmellReflexAgent(L, s, reach=0.0, drop=1e9, wall=0.0),
    "V2_full": lambda L, s: SmellReflexAgent(L, s),
}


def one(seed: int, tag: str, name: str) -> dict:
    lay = ms.layout("C0", seed, tag)
    w = World(ms.world_config("C0"), seed=seed, layout=lay.copy())
    w.cfg.senses.smell_enabled = tag == "on"
    live(VARIANTS[name](w.obs_layout, seed), w, STEPS)
    return dict(seed=seed, window=tag, agent=name, faints_1k=w.stats["faints"] * 1000 / STEPS,
                food_1k=w.stats["food_eaten"] * 1000 / STEPS)


def main() -> None:
    run = new_run("innate_step0", {"seeds": list(SEEDS), "steps": STEPS}, "step0")
    res = [one(s, t, n) for s in SEEDS for t in ("on", "off") for n in VARIANTS]
    write_json(run / "results.json", res)
    get = {(r["seed"], r["window"], r["agent"]): r for r in res}
    for t in ("on", "off"):
        print(f"\nwindow {t}: seed | random | V1 taxis | V2 full   (faints/1k; food/1k)")
        for s in SEEDS:
            print(s, " | ".join(f"{get[(s, t, n)]['faints_1k']:.2f} ({get[(s, t, n)]['food_1k']:.2f})" for n in VARIANTS))
    wins = sum(get[(s, "on", "V1_taxis")]["faints_1k"] < get[(s, "on", "random")]["faints_1k"] for s in SEEDS)
    v2 = sum(get[(s, "on", "V2_full")]["faints_1k"] < get[(s, "on", "random")]["faints_1k"] for s in SEEDS)
    print(json.dumps({"V1_beats_random_on": wins, "V2_beats_random_on": v2, "steps_1_3_run": wins >= 7}))
    print(run)


if __name__ == "__main__":
    main()
