"""Checks for research/PROTOCOL_LEARNABILITY.md: the measuring instruments must work before they measure anything."""
import numpy as np

from baselines.standard_learners import DQN, GAMMA, LinearSarsa, encode, epsilon
from benchmarks import learnability as lb
from world.config import N_ACTIONS


def test_input_is_abis_recoded_observation():
    w = lb.make_world("maze", 900, "train")
    L, obs = w.obs_layout, w.observe()
    x = encode(obs, L)
    assert x.shape == (L.size,)
    assert np.allclose(x[L.ray_dist], 1 - obs[L.ray_dist]) and np.isclose(x[L.energy], 1 - obs[L.energy])
    rest = np.ones(L.size, bool)
    rest[L.ray_dist] = rest[L.energy] = False
    assert np.array_equal(x[rest], obs[rest])


def test_abi_reward_is_abis_dopamine():
    """Same numbers as ABIAgent._dopamine over a real stretch of life, including faints and bumps."""
    from abi.agent import ABIAgent
    from abi.agent_ba import D3
    w = lb.make_world("maze", 900, "train")
    L, obs = w.obs_layout, w.observe()
    ag, rew, rng = ABIAgent(L, 1, "abi_intero", D3), lb.Reward("abi", obs, L), np.random.default_rng(0)
    ag._dopamine(float(obs[L.energy]), float(obs[L.pain]))
    seen = set()
    for _ in range(3000):
        obs, info = w.step(int(rng.integers(N_ACTIONS)))
        r = rew(obs, info)
        assert np.isclose(r, ag._dopamine(float(obs[L.energy]), float(obs[L.pain])))
        seen |= {k for k in ("fainted", "bumped") if info[k]}
    assert seen == {"fainted", "bumped"}


def test_task_reward():
    w = lb.make_world("maze", 900, "train")
    L = w.obs_layout
    obs = np.zeros(L.size, np.float32)
    obs[L.energy] = 0.5
    rew, after = lb.Reward("task", obs, L), obs.copy()
    after[L.energy] = 0.849
    assert np.isclose(rew(after, {"ate": True, "fainted": False}), 0.349 / 0.35)
    woke = obs.copy()
    woke[L.energy] = 0.9                                              # waking from a faint is never food
    assert rew(woke, {"ate": False, "fainted": True}) == -1.0


def test_n_step_return_stops_at_a_faint():
    d = DQN(3, 0)
    d.START = 10**9                                                   # store only
    for t in range(20):
        d.learn(np.full(3, t, np.float32), t % N_ACTIONS, 1.0, None, t == 7)
    x, a, ret, xn, boot = d.sample(np.array([0, 5, 8]))
    full = sum(GAMMA ** k for k in range(5))
    assert np.allclose(ret, [full, 1 + GAMMA + GAMMA ** 2, full])      # start 5: steps 5, 6, 7 (faint), then cut
    assert np.allclose(boot, [GAMMA ** 5, 0.0, GAMMA ** 5])
    assert x[:, 0].tolist() == [0, 5, 8] and xn[:, 0].tolist() == [5, 10, 13] and a.tolist() == [0, 0, 3]


def test_replay_never_reads_overwritten_steps():
    d = DQN(2, 0)
    d.CAP = 50
    d.X, d.A, d.R, d.D = d.X[:50], d.A[:50], d.R[:50], d.D[:50]
    d.START = 10**9
    for t in range(137):
        d.learn(np.full(2, t, np.float32), 0, 0.0, None, False)
    t0 = np.arange(max(0, d.t - d.CAP), d.t - d.N_STEP)                # exactly the range _update samples from
    x, _, _, xn, _ = d.sample(t0)
    assert np.array_equal(x[:, 0], t0) and np.array_equal(xn[:, 0], t0 + d.N_STEP)


def _cue_task(learner, steps: int) -> float:
    """Reward 1 for the action named by the cue. Returns greedy accuracy over all cues."""
    rng = np.random.default_rng(1)
    eye = np.eye(N_ACTIONS, dtype=np.float32)
    c = 0
    for _ in range(steps):
        x, a = eye[c], learner.act(eye[c])
        c2 = int(rng.integers(N_ACTIONS))
        learner.learn(x, a, float(a == c), eye[c2], False)
        c = c2
    return float(np.mean([np.argmax(learner.q(eye[k])) == k for k in range(N_ACTIONS)]))


def test_both_learners_solve_a_simple_cue_task():
    assert _cue_task(LinearSarsa(N_ACTIONS, 0, alpha=0.03), 20_000) == 1.0
    assert _cue_task(DQN(N_ACTIONS, 0, lr=1e-3, updates_per_step=1.0), 8_000) == 1.0


def test_evaluation_does_not_change_the_learner_and_lives_repeat():
    w = lb.make_world("maze", 900, "train")
    d = DQN(w.obs_layout.size, 3)
    before, state = [p.copy() for p in d._np], d.rng.bit_generator.state
    a, b = lb.evaluate(d, "maze", 900, 300), lb.evaluate(d, "maze", 900, 300)
    assert a == b and d.t == 0 and d.rng.bit_generator.state == state
    assert all(np.array_equal(p, q) for p, q in zip(before, d._np))
    assert epsilon(0) == 1.0 and np.isclose(epsilon(10**6), 0.05)


def test_train_and_eval_share_the_maze_but_not_the_randomness():
    a, b = lb.make_world("maze", 900, "train"), lb.make_world("maze", 900, "eval")
    la, lb_ = a.layout(), b.layout()
    assert np.array_equal(la.grid, lb_.grid) and np.array_equal(la.food_cells, lb_.food_cells)
    assert a.seed != b.seed


def test_verdict_needs_all_three_conditions():
    rnd = [3.0 + 0.01 * i for i in range(10)]
    assert lb.paired([2.0 + 0.01 * i for i in range(10)], rnd)["learns"]
    small = lb.paired([2.8 + 0.01 * i for i in range(10)], rnd)         # consistent but tiny: ratio > 0.75
    assert small["wins"] == 10 and small["ci"][1] < 0 and not small["learns"]
    few = lb.paired([1.0] * 7 + [3.5] * 3, rnd)                         # only 7/10 seeds
    assert few["wins"] == 7 and not few["learns"]


def test_seed_sets_are_separate_and_jobs_cover_every_cell():
    sets = [set(lb.TEST_SEEDS), set(lb.TUNE_SEEDS), set(lb.CONTROL_SEEDS), set(lb.DEBUG_SEEDS), {900}, set(range(10)), set(range(100, 110))]
    assert sum(map(len, sets)) == len(set().union(*sets))
    s = {f"{a}/{r}": {"S20": g[0], "S100": g[1] if a == "DQN" else g[0]} for a, g in lb.GRID.items() for r in lb.REWARDS}
    got = [(j["algo"], j["reward"], b, j["seed"]) for j in lb.test_jobs(s) if j["algo"] != "REF" for b in j["budgets"]]
    want = {(a, r, b, sd) for a in lb.GRID for r in lb.REWARDS for b in lb.BUDGETS for sd in lb.TEST_SEEDS}
    assert len(got) == len(set(got)) and set(got) == want


def test_d2_dqn_s100_is_the_validated_setting_even_if_tuning_prefers_another():
    assert lb.DQN_VALIDATED in lb.GRID["DQN"]
    res = [dict(algo=a, reward=r, setting=g, seed=0,
                checkpoints={b: {"faints_1k": float(i)} for b in ("20000", "100000")})
           for a, grid in lb.GRID.items() for r in lb.REWARDS for i, g in enumerate(grid)]
    c = lb.choose(res)                                                  # the first setting always looks best
    for r in lb.REWARDS:
        assert c[f"DQN/{r}"]["S100"] == lb.DQN_VALIDATED
        assert c[f"DQN/{r}"]["S20"] == lb.GRID["DQN"][0] != lb.DQN_VALIDATED
        assert c[f"LIN/{r}"]["S100"] == c[f"LIN/{r}"]["S20"] == lb.GRID["LIN"][0]


def test_tdq2_no_flag_never_reaches_the_learning_target(monkeypatch):
    """PROTOCOL_TD_CRITIC.md Q2: with flag False the learner gets done=False even on a faint step."""
    import numpy as np
    from benchmarks import learnability as L
    seen = []

    class Spy:
        def act(self, x):
            return 0                                   # always forward: bumps and faints come quickly
        def learn(self, x, a, r, x2, done):
            seen.append(done)
        def q(self, x):
            return np.zeros(5)

    monkeypatch.setattr(L, "make_learner", lambda *a, **k: Spy())
    monkeypatch.setattr(L, "evaluate", lambda *a, **k: dict(faints_1k=0.0, food_1k=0.0, bumps_1k=0.0))
    L.train(dict(algo="LIN", reward="abi", world="maze", seed=999, setting={}, budgets=[3_000], flag=False))
    assert len(seen) == 3_000 and not any(seen)


def test_tdq2_jobs_use_new_seeds_and_committed_settings():
    from benchmarks import learnability as L
    jobs = L.tdq2_jobs()
    assert {j["seed"] for j in jobs} == set(range(600, 610))
    assert {(j["flag"], j["setting"]["alpha"], tuple(j["budgets"])) for j in jobs if j["algo"] == "LIN"} == {
        (f, 0.1, (100_000, 500_000)) for f in (True, False)} | {(f, 0.03, (20_000,)) for f in (True, False)}
