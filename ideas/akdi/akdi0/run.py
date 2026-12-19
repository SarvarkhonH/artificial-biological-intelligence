"""AKDI-0: `python run.py dev` yoki `python run.py final`.

Yakuniy run faqat qulf.json dagi hash'lar mos kelsa va oldin boshlanmagan bo'lsa ishlaydi.
"""
import hashlib
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

import core
import evaluate as ev
import goals

ROOT = Path(__file__).resolve().parent
LOCKED = ["PROTOKOL.md", "OZGARISHLAR.md", "core.py", "goals.py", "evaluate.py",
          "run.py", "test_akdi0.py"]
DEV_SEEDS = list(range(1000, 1010))
FINAL_SEEDS = list(range(2000, 2020))
GRID = [(mode, th) for mode in ("aniq", "taxminiy") for th in (0.0, 0.1)]
NEUTRAL = ["R1", "R2", "R4", "R5", "R6", "R8"]
SECOND = ["R1", "R2", "R4", "R5", "R6"]
TAG = {"AKDI": 1, "R3": 2, "N1": 3, "N2": 4, "N3": 5,
       "R1": 11, "R2": 12, "R4": 14, "R5": 15, "R6": 16}
LAST_START = datetime(2026, 11, 30, 17, 45)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def hashes():
    return {f: sha(ROOT / f) for f in LOCKED if (ROOT / f).exists()}


def write_new(name, data):
    """Mavjud fayl ustiga yozmaydi."""
    path = ROOT / name
    with open(path, "x", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return sha(path)


def select(stage, name, seed, cfg=None):
    rng = np.random.default_rng([seed, TAG[name]])
    t = time.perf_counter()
    if name in core.TUNED:
        tools, mt = core.TUNED[name](stage, rng, *cfg)
    else:
        tools, mt = core.SIMPLE[name](stage, rng)
    if len(tools) > core.K_TOOLS or len(set(tools)) != len(tools) or mt.spent > stage.budget:
        raise RuntimeError(f"{name}/{seed}: chegara buzildi")
    return {"asboblar": [int(j) for j in tools], "sarf": int(mt.spent),
            "olchangan": len(mt.seen), "soniya": round(time.perf_counter() - t, 4)}


def feats(stage, name, tools, variant):
    return ev.features(stage, tools, variant, ids=(name == "R7"))


def mean_score(stage, tools_by_seed, name, goal_list, variant, model):
    """Urug'lar va maqsadlar bo'yicha o'rtacha balanced accuracy."""
    out = []
    for seed, tools in tools_by_seed.items():
        X = feats(stage, name, tools, variant)
        out.append(np.mean([ev.score(X, y, ev.sample(y, stage.sel, seed, gi), stage.test, model)
                            for gi, (_, y) in enumerate(goal_list)]))
    return float(np.mean(out))


def run_dev():
    if (ROOT / "qulf.json").exists():
        sys.exit("qulf.json allaqachon bor")
    t0 = time.perf_counter()
    stage = core.Stage(core.load_graphs(6), 5)
    assert len(stage.sel) == 52 and len(stage.test) == 156 and len(stage.patterns) == 29
    tools = {"R8": {s: [] for s in DEV_SEEDS}}
    info = {}
    for name in SECOND:
        info[name] = {s: select(stage, name, s) for s in DEV_SEEDS}
        tools[name] = {s: r["asboblar"] for s, r in info[name].items()}
    for name in ("AKDI", "R3"):
        for cfg in GRID:
            key = f"{name}|{cfg[0]}|{cfg[1]}"
            info[key] = {s: select(stage, name, s, cfg) for s in DEV_SEEDS}
            tools[key] = {s: r["asboblar"] for s, r in info[key].items()}
    goal_list, log = goals.choose(goals.DEV, [], stage.graphs, stage.sel, stage.test)
    if len(goal_list) < 2:
        sys.exit("tugallanmadi: dev maqsadlari yetarli emas")

    # 1-qadam: model AKDI-0 va R3 siz tanlanadi. max() tenglikda birinchisini oladi.
    step1 = []
    for variant in ev.VARIANTS:
        for model in ev.MODELS:
            vals = {nm: mean_score(stage, tools[nm], nm, goal_list, variant, model)
                    for nm in NEUTRAL}
            step1.append({"variant": variant, "model": list(model),
                          "ortacha": float(np.mean(list(vals.values()))), "usullar": vals})
    best = max(step1, key=lambda r: r["ortacha"])
    variant, model = best["variant"], tuple(best["model"])

    # 2-qadam: AKDI-0 va R3 alohida sozlanadi.
    tuned, grid_scores = {}, {}
    for name in ("AKDI", "R3"):
        rows = [(mean_score(stage, tools[f"{name}|{c[0]}|{c[1]}"], name, goal_list,
                            variant, model), c) for c in GRID]
        grid_scores[name] = [{"cfg": list(c), "ball": s} for s, c in rows]
        tuned[name] = list(max(rows, key=lambda r: r[0])[1])
    second = max(SECOND, key=lambda nm: best["usullar"][nm])

    res = {"vaqt": datetime.now().isoformat(timespec="seconds"),
           "soniya": round(time.perf_counter() - t0, 1), "byudjet": stage.budget,
           "maqsadlar": log, "model_tanlovi": step1, "grid": grid_scores,
           "tanlovlar": info}
    dev_hash = write_new("dev_natija.json", res)
    lock = {"vaqt": datetime.now().isoformat(timespec="seconds"),
            "variant": variant, "model": list(model), "sozlama": tuned,
            "ikkinchi_raqib": second, "dev_natija": dev_hash, "hash": hashes()}
    lock_hash = write_new("qulf.json", lock)
    print(json.dumps({"model": best, "grid": grid_scores, "maqsadlar": log,
                      "byudjet": stage.budget, "soniya": res["soniya"]},
                     ensure_ascii=False, indent=1))
    print("QULF", lock_hash, json.dumps(
        {k: lock[k] for k in ("variant", "model", "sozlama", "ikkinchi_raqib")},
        ensure_ascii=False))


def summarise(scores, rivals, seeds):
    """scores[usul][urug'] = {'asosiy': .., 'nazorat': ..}"""
    def diff(other, key):
        return ev.bootstrap([scores["AKDI"][s][key] - scores[other][s][key] for s in seeds])
    main = {r: diff(r, "asosiy") for r in rivals}
    control = {r: diff(r, "nazorat") for r in rivals}
    vs_n1 = diff("N1", "asosiy")
    verdict = ev.decide(list(main.values()), list(control.values()), vs_n1)
    other = {nm: diff(nm, "asosiy") for nm in scores if nm != "AKDI"}
    return {"hukm": verdict, "asosiy": main, "nazorat": control, "N1": vs_n1,
            "egizak_foydasi": "ko'rsatildi" if vs_n1["quyi"] > 0 else "ko'rsatilmadi",
            "barcha_farqlar": other}


def evaluate_all(stage, picks, goal_list, control_y, variant, model, seeds):
    scores, per_goal, active = {}, {}, {}
    allg = goal_list + [(goals.CONTROL[0], control_y)]
    for name in picks:
        scores[name], per_goal[name], active[name] = {}, {}, {}
        for seed in seeds:
            X = feats(stage, name, picks[name][seed]["asboblar"], variant)
            row = {nm: ev.score(X, y, ev.sample(y, stage.sel, seed, gi), stage.test, model)
                   for gi, (nm, y) in enumerate(allg)}
            per_goal[name][seed] = row
            scores[name][seed] = {"asosiy": float(np.mean([row[nm] for nm, _ in goal_list])),
                                  "nazorat": row[goals.CONTROL[0]]}
            tr = ev.farthest_first(X, stage.sel, seed)
            active[name][seed] = float(np.mean(
                [ev.score(X, y, tr, stage.test, model) for _, y in goal_list]))
    return scores, per_goal, active


def run_final():
    lock = json.loads((ROOT / "qulf.json").read_text(encoding="utf-8"))
    if hashes() != lock["hash"]:
        sys.exit("TO'XTADI: fayl hash'lari qulfga mos emas")
    if sha(ROOT / "dev_natija.json") != lock["dev_natija"]:
        sys.exit("TO'XTADI: dev_natija.json o'zgargan")
    if datetime.now() > LAST_START:
        sys.exit("tugallanmadi: 17:45 o'tdi")
    write_new("final_boshlandi.json", {"vaqt": datetime.now().isoformat(timespec="seconds"),
                                       "qulf": sha(ROOT / "qulf.json")})
    t0 = time.perf_counter()
    stage = core.Stage(core.load_graphs(7), 6)
    assert len(stage.sel) == 208 and len(stage.test) == 1044 and len(stage.patterns) == 141
    cfg = {k: tuple(v) for k, v in lock["sozlama"].items()}
    cfg.update({k: cfg["AKDI"] for k in ("N1", "N2", "N3")})
    names = ["AKDI", "R3"] + SECOND + ["N1", "N2", "N3"]
    picks = {nm: {s: select(stage, nm, s, cfg.get(nm)) for s in FINAL_SEEDS} for nm in names}
    empty = {"asboblar": [], "sarf": 0, "olchangan": 0, "soniya": 0.0}
    picks["R7"] = {s: dict(empty) for s in FINAL_SEEDS}
    picks["R8"] = {s: dict(empty) for s in FINAL_SEEDS}
    for rows in picks.values():
        for r in rows.values():
            r["sinov_sarfi"] = int(stage.costs[np.ix_(stage.test, r["asboblar"])].sum()) \
                if r["asboblar"] else 0
    sel_hash = write_new("final_tanlov.json", picks)
    print("TANLOV QULFLANDI", sel_hash, flush=True)

    # Maqsadlar faqat shu yerdan boshlab hisoblanadi (OZGARISHLAR 1).
    goal_list, log = goals.choose(goals.FINAL, goals.RESERVE, stage.graphs, stage.sel, stage.test)
    control_y = goals.labels(goals.CONTROL[1], stage.graphs)
    if len(goal_list) < 6:
        write_new("final_natija.json", {"hukm": "tugallanmadi", "maqsadlar": log})
        sys.exit("tugallanmadi: maqsadlar yetarli emas")
    scores, per_goal, active = evaluate_all(stage, picks, goal_list, control_y,
                                            lock["variant"], tuple(lock["model"]), FINAL_SEEDS)
    rivals = ["R3", lock["ikkinchi_raqib"]]
    out = summarise(scores, rivals, FINAL_SEEDS)
    table = {}
    for nm in picks:
        rows = picks[nm].values()
        table[nm] = {
            "asosiy": float(np.mean([scores[nm][s]["asosiy"] for s in FINAL_SEEDS])),
            "nazorat": float(np.mean([scores[nm][s]["nazorat"] for s in FINAL_SEEDS])),
            "R9_faol": float(np.mean([active[nm][s] for s in FINAL_SEEDS])),
            "asbob": float(np.mean([len(r["asboblar"]) for r in rows])),
            "sarf_%": 100 * float(np.mean([r["sarf"] for r in rows])) / stage.budget,
            "sinov_sarfi": float(np.mean([r["sinov_sarfi"] for r in rows])),
            "soniya": float(np.mean([r["soniya"] for r in rows])),
            "maqsad": {g: float(np.mean([per_goal[nm][s][g] for s in FINAL_SEEDS]))
                       for g in per_goal[nm][FINAL_SEEDS[0]]}}
    out.update({"vaqt": datetime.now().isoformat(timespec="seconds"),
                "soniya": round(time.perf_counter() - t0, 1), "byudjet": stage.budget,
                "tanlov_hash": sel_hash, "maqsadlar": log, "jadval": table,
                "xom": per_goal, "faol_xom": active})
    res_hash = write_new("final_natija.json", out)
    show = {k: out[k] for k in ("hukm", "asosiy", "nazorat", "N1", "egizak_foydasi",
                                "barcha_farqlar", "soniya", "byudjet", "maqsadlar", "jadval")}
    print(json.dumps(show, ensure_ascii=False, indent=1))
    print("NATIJA", res_hash)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"dev": run_dev, "final": run_final}[sys.argv[1]]()
