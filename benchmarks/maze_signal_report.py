"""Seed-by-seed tables and the registered criteria of research/PROTOCOL_MAZE_SIGNAL.md, from results.json files.

    python -m benchmarks.maze_signal_report            # every condition found under results/maze_signal
"""
from __future__ import annotations

import glob
import json

import numpy as np


def load():
    out = {}
    for f in sorted(glob.glob("results/maze_signal/2*-C?/results.json")):
        for r in json.load(open(f)):
            out[(r["cond"], r["arm"], r["seed"])] = r
    return out


def _m(x):
    return float(np.mean([v for v in x if v is not None])) if any(v is not None for v in x) else None


def table(d, cond):
    seeds = sorted({s for c, a, s in d if c == cond and (c, "exd_frozen", s) in d and (c, "exd_intero", s) in d})
    rows, diff, L, E, N = [], [], [], [], []
    for s in seeds:
        a, b = d[(cond, "exd_intero", s)]["summary"]["on"], d[(cond, "exd_frozen", s)]["summary"]["on"]
        df = a["faints_1k"] - b["faints_1k"]
        l = (a["faints_q"][3] - a["faints_q"][0]) - (b["faints_q"][3] - b["faints_q"][0])
        e = None if a["E_q"][3] is None or b["E_q"][3] is None else a["E_q"][3] - b["E_q"][3]
        n = None if a["N_q"][3] is None or b["N_q"][3] is None else a["N_q"][3] - b["N_q"][3]
        diff.append(df); L.append(l); E.append(e); N.append(n)
        raw = a["raw_da_1k"]
        rows.append(f"| {s} | {a['faints_1k']:.2f} | {b['faints_1k']:.2f} | {df:+.2f} | {a['random_faints_1k']:.2f} | "
                    f"{a['food_1k']:.2f} / {b['food_1k']:.2f} | {a['bumps_1k']:.0f} / {b['bumps_1k']:.0f} | "
                    f"{' '.join(f'{x:.1f}' for x in a['faints_q'])} | {' '.join(f'{x:.1f}' for x in b['faints_q'])} | "
                    f"{l:+.1f} | {'-' if e is None else f'{e:+.2f}'} | {'-' if n is None else f'{n:+.0f}'} | "
                    f"{raw.get('food', [0, 0])[1]:+.2f} / {raw.get('bump', [0, 0])[1]:+.2f} / "
                    f"{raw.get('hazard', [0, 0])[1]:+.2f} / {raw.get('faint', [0, 0])[1]:+.2f} |")
    frz = np.mean([d[(cond, "exd_frozen", s)]["summary"]["on"]["faints_1k"] for s in seeds]) if seeds else None
    head = ("| seed | faints/1k learn | frozen | diff | random | food/1k learn / frozen | bumps/1k learn / frozen | "
            "quarters learn | quarters frozen | L | E (Q4) | N (Q4) | raw DA/1k learn: food / bump / hazard / faint |\n"
            "|" + "---|" * 14)
    verdict = None
    if len(seeds) == 10:
        if frz < 0.5:   # registered floor fallback: food / 1k, more is better
            fd = [d[(cond, "exd_intero", s)]["summary"]["on"]["food_1k"] - d[(cond, "exd_frozen", s)]["summary"]["on"]["food_1k"] for s in seeds]
            learns = sum(x > 0 for x in fd) >= 7 and np.mean(fd) > 0
        else:
            learns = sum(x < 0 for x in diff) >= 7 and np.mean(diff) < 0
        verdict = dict(learns=bool(learns), better=int(sum(x < 0 for x in diff)), mean_diff=float(np.mean(diff)),
                       L_neg=int(sum(x < 0 for x in L)), E_pos=int(sum(x is not None and x > 0 for x in E)),
                       N_better=int(sum(x is not None and x < 0 for x in N)), frozen_mean=float(frz))
    return head + "\n" + "\n".join(rows), diff, verdict


def main():
    d = load()
    conds = sorted({c for c, _, _ in d})
    c0 = {s: d[("C0", "exd_intero", s)]["summary"]["on"]["faints_1k"] - d[("C0", "exd_frozen", s)]["summary"]["on"]["faints_1k"]
          for s in range(100, 110) if ("C0", "exd_intero", s) in d and ("C0", "exd_frozen", s) in d}
    for c in conds:
        t, diff, v = table(d, c)
        print(f"\n### {c}\n{t}")
        if v:
            seeds = sorted({s for cc, a, s in d if cc == c})
            if c != "C0" and len(c0) == 10:
                v["better_than_C0"] = int(sum(dx < c0[s] for s, dx in zip(seeds, diff)))
            print(v)


if __name__ == "__main__":
    main()
