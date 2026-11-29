import sys
sys.path.insert(0, r"C:\Users\sarva\Desktop\abi-wt-expand")
from benchmarks import learnability as lb
from common.runlog import new_run
if __name__ == "__main__":
    jobs = [dict(algo="DQN", reward="task", world="easy", seed=s, setting={"lr": lr, "updates_per_step": 1.0},
                 budgets=[20_000, 40_000, 60_000, 80_000, 100_000]) for lr in (1e-3, 3e-4) for s in lb.CONTROL_SEEDS]
    run = new_run("learnability_diagnosis", {"deviation": "D1", "jobs": jobs}, "D1")
    print(run, flush=True)
    for r in sorted(lb.run_all(jobs, run), key=lambda r: (-r["setting"]["lr"], r["seed"])):
        print(r["setting"]["lr"], r["seed"], {k: (round(c["food_1k"], 2), round(c["bumps_1k"]), c["actions"]) for k, c in r["checkpoints"].items()})
