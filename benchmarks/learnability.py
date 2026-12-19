"""Runner for research/PROTOCOL_LEARNABILITY.md (6449c45): can a standard learner learn the C0 maze?

    python -m benchmarks.learnability smoke      # seed 900: crash and speed only
    python -m benchmarks.learnability control    # D2: positive control on fresh seeds 213-215, once (must pass before tune)
    python -m benchmarks.learnability tune       # seeds 200-203, writes the chosen settings (then commit them)
    python -m benchmarks.learnability test       # seeds 300-309, once, needs the committed settings
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import subprocess
import time
from pathlib import Path

import numpy as np

from common.runlog import RESULTS, new_run, write_json
from common.seeding import stream

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = ROOT / "benchmarks" / "learnability_settings.json"
CODE = ["benchmarks/learnability.py", "benchmarks/learnability_settings.json", "baselines/standard_learners.py",
        "benchmarks/maze_signal.py", "world", "common"]
WORKERS, EVAL_STEPS, EVAL_EPS, ABI_STEPS = 2, 50_000, 0.05, 20_000
TEST_SEEDS, TUNE_SEEDS, CONTROL_SEEDS = list(range(300, 310)), list(range(200, 204)), [213, 214, 215]
DEBUG_SEEDS = [210, 211, 212]                              # attempt 1 + D1 diagnosis; never validate on these
DQN_VALIDATED = {"lr": 3e-4, "updates_per_step": 1.0}      # D2: control setting = DQN's fixed S100
BUDGETS = (20_000, 100_000, 500_000)
REWARDS = ("abi", "task")
GRID = {"LIN": [{"alpha": v} for v in (0.003, 0.01, 0.03, 0.1)],
        "DQN": [{"lr": lr, "updates_per_step": u} for lr in (3e-4, 1e-3) for u in (0.25, 1.0)]}
T975_DF9 = 2.2622


# ------------------------------------------------------------------------------------------------- worlds, rewards
def make_world(kind: str, seed: int, role: str):
    from benchmarks import maze_signal as ms
    from world.config import WorldConfig
    from world.env import World
    from world.generate import generate
    if kind == "maze":
        cfg, lay = ms.world_config("C0"), ms.layout("C0", seed, "on")
    else:
        cfg = WorldConfig(kind="arena", obstacle_density=0.0, n_food=12, n_hazards=0)
        cfg.physics.respawn_delay = 50
        lay = generate(cfg, stream(seed, "learnab.control.layout"))
    cfg.senses.smell_enabled = True
    wseed = int(stream(seed, f"learnab.{role}.world").integers(0, 2**31 - 1))
    return World(cfg, seed=wseed, layout=lay.copy())


class Reward:
    """`abi`: ABIAgent._dopamine (D3, before the baseline), from the observation only.
    `task`: food energy / 0.35 - 1 per faint (uses the world's ate / fainted flags)."""

    def __init__(self, kind: str, obs, L):
        from abi.agent_ba import D3
        self.kind, self.L, self.c, self.prev = kind, L, D3, float(obs[L.energy])

    def __call__(self, obs, info) -> float:
        c, e, pain, prev = self.c, float(obs[self.L.energy]), float(obs[self.L.pain]), self.prev
        self.prev = e
        if self.kind == "task":
            # on an `ate` step the body also pays its tiny upkeep; a faint never coincides with eating
            return (max(e - prev, 0.0) / 0.35 if info["ate"] else 0.0) - float(info["fainted"])
        da = 0.0
        if e - prev > c.eat_thr:
            da += c.da_food * (e - prev) * (1.0 - prev)
        if pain > 0.0:
            da -= c.da_pain * pain
        return da


def make_learner(algo: str, setting: dict, n_in: int, seed: int):
    from baselines.standard_learners import DQN, LinearSarsa
    return {"LIN": LinearSarsa, "DQN": DQN}[algo](n_in, seed, **setting)


def rates(stats: dict, steps: int) -> dict:
    return dict(faints_1k=stats["faints"] * 1000 / steps, food_1k=stats["food_eaten"] * 1000 / steps,
                bumps_1k=stats["bumps"] * 1000 / steps)


# ------------------------------------------------------------------------------------------------------------ jobs
def evaluate(learner, kind: str, seed: int, steps: int = EVAL_STEPS) -> dict:
    """Frozen weights, epsilon 0.05, separate world. Never touches the learner's state or random stream."""
    from baselines.standard_learners import encode
    from world.config import N_ACTIONS
    w, rng = make_world(kind, seed, "eval"), stream(seed, "learnab.eval.agent")
    obs, acts = w.observe(), np.zeros(N_ACTIONS, int)
    for _ in range(steps):
        x = encode(obs, w.obs_layout)
        a = int(rng.integers(N_ACTIONS)) if rng.random() < EVAL_EPS else int(np.argmax(learner.q(x)))
        acts[a] += 1
        obs, _ = w.step(a)
    return dict(**rates(w.stats, steps), actions=(acts / steps).round(3).tolist())


def train(job: dict) -> dict:
    from baselines.standard_learners import encode
    t0 = time.perf_counter()
    kind, seed, budgets = job["world"], job["seed"], sorted(job["budgets"])
    w = make_world(kind, seed, "train")
    L = w.obs_layout
    learner = make_learner(job["algo"], job["setting"], L.size, seed)
    out = dict(job, checkpoints={}, untrained=evaluate(learner, kind, seed) if job.get("untrained") else None)
    obs = w.observe()
    reward, x = Reward(job["reward"], obs, L), encode(obs, L)
    for t in range(1, budgets[-1] + 1):
        a = learner.act(x)
        obs, info = w.step(a)
        x2 = encode(obs, L)
        # PROTOCOL_TD_CRITIC.md Q2: job["flag"] False -> the learning target never sees the world's `fainted` flag
        learner.learn(x, a, reward(obs, info), x2, info["fainted"] if job.get("flag", True) else False)
        x = x2
        if t == ABI_STEPS:
            out["online_20k"] = rates(w.stats, t)
        if t in budgets:
            ev = evaluate(learner, kind, seed)
            probe = learner.q(x)
            out["checkpoints"][str(t)] = dict(ev, finite=bool(np.isfinite(probe).all()))
    out["wall_s"] = time.perf_counter() - t0
    return out


def reference(job: dict) -> dict:
    from baselines.random_agent import RandomAgent
    from baselines.smell_reflex import SmellReflexAgent
    from benchmarks.scenarios import live
    t0, kind, seed, out = time.perf_counter(), job["world"], job["seed"], dict(job)
    for name, make in (("random", lambda L: RandomAgent(seed)), ("smell", lambda L: SmellReflexAgent(L, seed))):
        w = make_world(kind, seed, "eval")
        live(make(w.obs_layout), w, EVAL_STEPS)
        out[name] = rates(w.stats, EVAL_STEPS)
    w = make_world(kind, seed, "train")
    live(RandomAgent(seed), w, ABI_STEPS)
    out["random_online_20k"] = rates(w.stats, ABI_STEPS)
    out["wall_s"] = time.perf_counter() - t0
    return out


def run_job(job: dict) -> dict:
    return reference(job) if job["algo"] == "REF" else train(job)


def run_all(jobs: list[dict], run: Path) -> list[dict]:
    jobs = sorted(jobs, key=lambda j: -max(j.get("budgets", [0])) * (2 if j["algo"] == "DQN" else 1))   # long first
    res = []
    with mp.Pool(WORKERS) as pool:
        for r in pool.imap_unordered(run_job, jobs):
            res.append(r)
            cps = " ".join(f"{b}: {c['faints_1k']:.2f}/{c['food_1k']:.2f}" for b, c in r.get("checkpoints", {}).items())
            if r["algo"] == "REF":
                cps = f"random {r['random']['faints_1k']:.2f}/{r['random']['food_1k']:.2f}"
            print(f"[{len(res)}/{len(jobs)}] {r['algo']} {r.get('reward', '')} {r.get('setting', '')} seed {r['seed']}  "
                  f"faints/food per 1k  {cps}  ({r['wall_s']:.0f}s)", flush=True)
            write_json(run / "results.json", res)
    return res


def refs(world: str, seeds) -> list[dict]:
    return [dict(algo="REF", world=world, seed=s) for s in seeds]


# ---------------------------------------------------------------------------------------------------------- stages
def control_verdict(res: list[dict]) -> dict:
    rnd = {r["seed"]: r["random"]["food_1k"] for r in res if r["algo"] == "REF"}
    rows = [dict(seed=r["seed"], learner=r["checkpoints"]["100000"]["food_1k"], random=rnd[r["seed"]])
            for r in sorted((r for r in res if r["algo"] == "DQN"), key=lambda r: r["seed"])]
    ok = len(rows) == 3 and all(x["learner"] >= 1.5 * x["random"] for x in rows)
    return dict(rows=rows, passes=bool(ok))


def choose(res: list[dict]) -> dict:
    out = {}
    for algo, grid in GRID.items():
        for rew in REWARDS:
            table = [{b: float(np.mean([r["checkpoints"][b]["faints_1k"] for r in res
                                        if r["algo"] == algo and r["reward"] == rew and r["setting"] == s]))
                      for b in ("20000", "100000")} for s in grid]
            pick = {k: grid[min(range(len(grid)), key=lambda i: (table[i][b], i))]
                    for k, b in (("S20", "20000"), ("S100", "100000"))}
            if algo == "DQN":
                pick["S100"] = dict(DQN_VALIDATED)                     # D2: not chosen by tuning
            out[f"{algo}/{rew}"] = dict(**pick, table=[dict(setting=s, **t) for s, t in zip(grid, table)])
    return out


def test_jobs(settings: dict) -> list[dict]:
    jobs = refs("maze", TEST_SEEDS)
    for pair, s in settings.items():
        algo, rew = pair.split("/")
        base = dict(algo=algo, reward=rew, world="maze")
        for seed in TEST_SEEDS:
            same = s["S20"] == s["S100"]
            jobs.append(dict(base, seed=seed, setting=s["S100"], untrained=True,
                             budgets=list(BUDGETS) if same else list(BUDGETS[1:]), role="S100"))
            if not same:
                jobs.append(dict(base, seed=seed, setting=s["S20"], budgets=[BUDGETS[0]], role="S20"))
    return jobs


TDQ2_SEEDS = list(range(600, 610))                         # PROTOCOL_TD_CRITIC.md: new seeds, run once


def tdq2_jobs(algos=("LIN",), budgets_dqn=(20_000, 100_000)) -> list[dict]:
    """Q2 of PROTOCOL_TD_CRITIC.md: R-abi, committed settings, with and without the faint flag (DQN: without only)."""
    s = json.loads(SETTINGS.read_text())
    jobs = refs("maze", TDQ2_SEEDS)
    for algo in algos:
        st = s[f"{algo}/abi"]
        for flag in ((True, False) if algo == "LIN" else (False,)):
            base = dict(algo=algo, reward="abi", world="maze", flag=flag)
            for seed in TDQ2_SEEDS:
                if algo == "LIN":
                    jobs.append(dict(base, seed=seed, setting=st["S100"], budgets=list(BUDGETS[1:]), role="S100"))
                    jobs.append(dict(base, seed=seed, setting=st["S20"], budgets=[BUDGETS[0]], role="S20"))
                else:
                    jobs.append(dict(base, seed=seed, setting=st["S100"], budgets=[b for b in budgets_dqn if b > 20_000],
                                     role="S100"))
                    jobs.append(dict(base, seed=seed, setting=st["S20"], budgets=[20_000], role="S20"))
    return jobs


def tdq2_verdict(res: list[dict]) -> dict:
    """The Q2 rule (= `paired`, the learnability rule) per algorithm x flag x budget, against random."""
    ref = {r["seed"]: r for r in res if r["algo"] == "REF"}
    rnd = [ref[s]["random"]["faints_1k"] for s in TDQ2_SEEDS]
    cells = {}
    for r0 in res:
        if r0["algo"] == "REF":
            continue
        for b in r0["checkpoints"]:
            key = f"{r0['algo']}/{'flag' if r0['flag'] else 'noflag'}/{b}"
            if key in cells:
                continue
            by = {r["seed"]: r["checkpoints"][b] for r in res if r["algo"] == r0["algo"]
                  and r.get("flag") == r0["flag"] and b in r.get("checkpoints", {})}
            if sorted(by) != TDQ2_SEEDS:
                continue
            f = [by[s]["faints_1k"] for s in TDQ2_SEEDS]
            cells[key] = dict(paired(f, rnd), faints=f, food=float(np.mean([by[s]["food_1k"] for s in TDQ2_SEEDS])),
                              finite=all(by[s]["finite"] for s in TDQ2_SEEDS))
    return dict(cells=dict(sorted(cells.items())), random=rnd, random_mean=float(np.mean(rnd)),
                random_food=float(np.mean([ref[s]["random"]["food_1k"] for s in TDQ2_SEEDS])))


def paired(learner, random) -> dict:
    a, b = np.asarray(learner, float), np.asarray(random, float)
    d = a - b
    half = T975_DF9 * d.std(ddof=1) / math.sqrt(len(d))
    ci = [float(d.mean() - half), float(d.mean() + half)]
    wins, ratio = int((d < 0).sum()), float(a.mean() / b.mean())
    return dict(wins=wins, mean_diff=float(d.mean()), ci=ci, ratio=ratio,
                learns=bool(wins >= 8 and ci[1] < 0 and ratio <= 0.75))


def test_verdict(res: list[dict]) -> dict:
    ref = {r["seed"]: r for r in res if r["algo"] == "REF"}
    rnd = [ref[s]["random"]["faints_1k"] for s in TEST_SEEDS]
    cells = {}
    for algo in GRID:
        for rew in REWARDS:
            for b in BUDGETS:
                by = {r["seed"]: r["checkpoints"][str(b)] for r in res if r["algo"] == algo
                      and r.get("reward") == rew and str(b) in r.get("checkpoints", {})}
                f = [by[s]["faints_1k"] for s in TEST_SEEDS]
                cells[f"{algo}/{rew}/{b}"] = dict(
                    paired(f, rnd), faints=f, mean=float(np.mean(f)),
                    food=float(np.mean([by[s]["food_1k"] for s in TEST_SEEDS])),
                    finite=all(by[s]["finite"] for s in TEST_SEEDS))
    win = [k for k, c in cells.items() if c["learns"]]
    if any("/abi/20000" in k for k in win):
        reading = "R-abi learns at 20000: the gap is in our brain or rule"
    elif any("/task/20000" in k for k in win):
        reading = "only R-task learns at 20000: ABI's reward signal is a likely part of the problem"
    elif win:
        reading = "learns only with 100000+ steps: consistent with too little experience per life"
    else:
        reading = "no pair learns: not proof of unlearnability, but stop spending time on this maze"
    mean = lambda f: float(np.mean([f(ref[s]) for s in TEST_SEEDS]))
    return dict(reading=reading, weak=len(win) == 1, learns=win, cells=cells, random=rnd,
                random_mean=float(np.mean(rnd)), random_food=mean(lambda r: r["random"]["food_1k"]),
                smell=dict(paired([ref[s]["smell"]["faints_1k"] for s in TEST_SEEDS], rnd),
                           mean=mean(lambda r: r["smell"]["faints_1k"]), food=mean(lambda r: r["smell"]["food_1k"])),
                random_online_20k=mean(lambda r: r["random_online_20k"]["faints_1k"]))


def require_committed() -> None:
    for p in CODE:
        tracked = subprocess.run(["git", "ls-files", "--error-unmatch", p], cwd=ROOT, capture_output=True)
        clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", p], cwd=ROOT)
        if tracked.returncode or clean.returncode:
            raise SystemExit(f"{p} is not committed: the test needs frozen code and settings")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("smoke", "control", "tune", "test", "tdq2", "tdq2-dqn"))
    stage = ap.parse_args().stage
    if stage == "test":
        require_committed()
        root = RESULTS / "learnability_test"
        if root.exists() and any(root.iterdir()):
            raise SystemExit("a test run already exists: seeds 300-309 are run once")
    if stage == "tune":
        done = sorted((RESULTS / "learnability_control").glob("*-D2/verdict.json"))
        if len(done) != 1 or not json.loads(done[0].read_text())["passes"]:
            raise SystemExit("the D2 positive control has not passed")
    if stage == "control" and list((RESULTS / "learnability_control").glob("*-D2")):
        raise SystemExit("the D2 control already ran: seeds 213-215 are used once")
    run = new_run(f"learnability_{stage}", {"stage": stage, "eval_steps": EVAL_STEPS, "grid": GRID},
                  "D2" if stage == "control" else "")
    print(run, flush=True)
    if stage == "smoke":
        run_all([dict(algo=a, reward="abi", world="maze", seed=900, setting=GRID[a][-1], budgets=[5_000])
                 for a in GRID] + refs("maze", [900]), run)
    elif stage == "control":
        jobs = [dict(algo="DQN", reward="task", world="easy", seed=s, budgets=[100_000],
                     setting=dict(DQN_VALIDATED)) for s in CONTROL_SEEDS]
        v = control_verdict(run_all(jobs + refs("easy", CONTROL_SEEDS), run))
        write_json(run / "verdict.json", v)
        print(json.dumps(v, indent=1))
    elif stage == "tune":
        jobs = [dict(algo=a, reward=r, world="maze", seed=s, setting=g, budgets=[20_000, 100_000])
                for a in GRID for r in REWARDS for g in GRID[a] for s in TUNE_SEEDS]
        chosen = choose(run_all(jobs + refs("maze", TUNE_SEEDS), run))
        write_json(run / "chosen.json", chosen)
        SETTINGS.write_text(json.dumps({k: {"S20": v["S20"], "S100": v["S100"]} for k, v in chosen.items()},
                                       indent=1) + "\n", encoding="utf-8")
        print(json.dumps(chosen, indent=1))
    elif stage in ("tdq2", "tdq2-dqn"):
        root = RESULTS / f"learnability_{stage}"
        if len(list(root.iterdir())) > 1:
            raise SystemExit(f"{stage} already ran: seeds 600-609 are run once")
        if stage == "tdq2":
            res = run_all(tdq2_jobs(), run)
        else:
            first = sorted((RESULTS / "learnability_tdq2").glob("*/results.json"))
            if len(first) != 1:
                raise SystemExit("run stage tdq2 first: its random references are reused")
            res = [r for r in json.loads(first[0].read_text()) if r["algo"] == "REF"]
            res += run_all([j for j in tdq2_jobs(("DQN",)) if j["algo"] == "DQN"], run)
        v = tdq2_verdict(res)
        write_json(run / "verdict.json", v)
        print(json.dumps({k: (dict(c, faints=None) if isinstance(c, dict) else c) for k, c in v["cells"].items()},
                         indent=1))
    else:
        v = test_verdict(run_all(test_jobs(json.loads(SETTINGS.read_text())), run))
        write_json(run / "verdict.json", v)
        print(json.dumps(v, indent=1))


if __name__ == "__main__":
    main()
