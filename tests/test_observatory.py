import numpy as np

from baselines.random_agent import RandomAgent
from observatory.development import curves, mean_ci95
from observatory.recorder import EV_FAINTED, LifeRecorder, load_life
from world.env import World


def _life(tmp_path, steps=2500, brain=False):
    w = World(seed=3)
    agent = RandomAgent(3)
    rec = LifeRecorder(tmp_path / "life", w, chunk=1000)
    obs = w.observe()
    observed = []
    for i in range(steps):
        a = agent.act(obs)
        obs, info = w.step(a)
        observed.append(obs)
        rec.step(obs, a, info, brain={"pred_error": float(i)} if brain and i % 2 == 0 else None)
    rec.close()
    return w, rec, np.array(observed)


def test_records_every_step_across_chunks(tmp_path):
    w, rec, observed = _life(tmp_path)
    life = load_life(tmp_path / "life")
    assert rec.n_chunks == 3
    assert np.array_equal(life["t"], np.arange(1, 2501))
    L = w.obs_layout
    assert np.allclose(life["energy"], observed[:, L.energy], atol=1e-3)
    assert int((life["events"] & EV_FAINTED > 0).sum()) == w.stats["faints"]


def test_recorder_does_not_change_the_life(tmp_path):
    """Observing must not alter what happens (no feedback)."""
    _, _, with_rec = _life(tmp_path)
    w, agent = World(seed=3), RandomAgent(3)
    obs = w.observe()
    without = []
    for _ in range(2500):
        obs, _ = w.step(agent.act(obs))
        without.append(obs)
    assert np.array_equal(with_rec, np.array(without))


def test_brain_signals_are_aligned_with_steps(tmp_path):
    _life(tmp_path, steps=2000, brain=True)
    life = load_life(tmp_path / "life")
    pe = life["brain_pred_error"]
    assert pe[0] == 0.0 and np.isnan(pe[1]) and pe[1998] == 1998.0


def test_development_curves(tmp_path):
    _life(tmp_path, steps=3000)
    c = curves(load_life(tmp_path / "life"))
    assert len(c["age"]) == 3 and c["age"][-1] == 3000
    m, h = mean_ci95(np.array([1.0, 2.0, 3.0, 4.0, 5.0]))
    assert m == 3.0 and abs(h - 2.776 * np.std([1, 2, 3, 4, 5], ddof=1) / np.sqrt(5)) < 1e-9
