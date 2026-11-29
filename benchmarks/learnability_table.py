"""Full results table for research/PROTOCOL_LEARNABILITY.md, rebuilt from results.json (never from verdict.json).
Committed before the test run. Prints all 12 cells, whether they pass or not.

    python -m benchmarks.learnability_table results/learnability_test/<run>
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from benchmarks import learnability as lb


def rows(res: list[dict]) -> tuple[list[str], dict]:
    v = lb.test_verdict(res)
    ref = {r["seed"]: r for r in res if r["algo"] == "REF"}
    out = ["| learner | reward | steps | faints/1k | ratio to random | better seeds | mean diff [95% CI] | food/1k "
           "| learns (all 3 rules) |", "|---|---|---|---|---|---|---|---|---|"]
    for k, c in v["cells"].items():
        algo, rew, b = k.split("/")
        out.append(f"| {algo} | R-{rew} | {int(b):,} | {c['mean']:.2f} | {c['ratio']:.2f} | {c['wins']}/10 | "
                   f"{c['mean_diff']:+.2f} [{c['ci'][0]:+.2f}, {c['ci'][1]:+.2f}] | {c['food']:.2f} | "
                   f"{'YES' if c['learns'] else 'no'} |")
    s = v["smell"]
    out += ["", "References, same evaluation:", "| agent | faints/1k | ratio | better seeds | food/1k |",
            "|---|---|---|---|---|",
            f"| random | {v['random_mean']:.2f} | 1.00 | - | {v['random_food']:.2f} |",
            f"| smell-reflex | {s['mean']:.2f} | {s['ratio']:.2f} | {s['wins']}/10 | {s['food']:.2f} |"]
    for algo in lb.GRID:
        for rew in lb.REWARDS:
            un = {r["seed"]: r["untrained"] for r in res
                  if r["algo"] == algo and r.get("reward") == rew and r.get("untrained")}
            f = [un[x]["faints_1k"] for x in lb.TEST_SEEDS]
            p = lb.paired(f, v["random"])
            out.append(f"| untrained {algo} (R-{rew}) | {np.mean(f):.2f} | {p['ratio']:.2f} | {p['wins']}/10 | "
                       f"{np.mean([un[x]['food_1k'] for x in lb.TEST_SEEDS]):.2f} |")
    out += ["", "Online, first 20 000 training steps with exploration (descriptive; S20 setting):",
            "| learner | reward | faints/1k | random online | better seeds |", "|---|---|---|---|---|"]
    for algo in lb.GRID:
        for rew in lb.REWARDS:
            on = {r["seed"]: r["online_20k"]["faints_1k"] for r in res
                  if r["algo"] == algo and r.get("reward") == rew and "20000" in r.get("checkpoints", {})}
            wins = sum(on[x] < ref[x]["random_online_20k"]["faints_1k"] for x in lb.TEST_SEEDS)
            out.append(f"| {algo} | R-{rew} | {np.mean([on[x] for x in lb.TEST_SEEDS]):.2f} | "
                       f"{v['random_online_20k']:.2f} | {wins}/10 |")
    out += ["", "Per seed, faints/1k at evaluation:",
            "| cell | " + " | ".join(map(str, lb.TEST_SEEDS)) + " |", "|---|" + "---|" * 10,
            "| random | " + " | ".join(f"{x:.2f}" for x in v["random"]) + " |"]
    for k, c in v["cells"].items():
        out.append(f"| {k} | " + " | ".join(f"{x:.2f}" for x in c["faints"]) + " |")
    out += ["", f"All network outputs finite: {all(c['finite'] for c in v['cells'].values())}",
            f"Passing cells: {v['learns'] or 'none'}" + ("  (only one: WEAK, needs replication)" if v["weak"] else ""),
            f"Registered reading: {v['reading']}"]
    return out, v


def main() -> None:
    run = Path(sys.argv[1])
    raw = (run / "results.json").read_bytes()
    out, v = rows(json.loads(raw))
    print(f"results.json SHA-256 {hashlib.sha256(raw).hexdigest()}")
    print("git commit of the run:", json.loads((run / "config.json").read_text())["git_commit"], "\n")
    print("\n".join(out))
    saved = run / "verdict.json"
    if saved.exists():
        print("verdict.json agrees with this table:", json.loads(saved.read_text()) == json.loads(json.dumps(v)))


if __name__ == "__main__":
    main()
