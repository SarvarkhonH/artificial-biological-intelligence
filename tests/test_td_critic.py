import numpy as np

from abi.td_critic import TDCritic, conditioning


def test_first_step_gives_zero_and_no_update():
    c = TDCritic(3)
    assert c.step(np.array([1.0, 0, 0]), 5.0) == 0.0
    assert not c.v.any() and c.n_updates == 0


def test_delta_is_td_error_and_update_is_local():
    c = TDCritic(2, gamma=0.5, lam=0.0, alpha=1.0)
    c.v[:] = [1.0, 2.0, 0.5]                         # last entry: bias
    x0, x1 = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    c.step(x0, 0.0)
    d = c.step(x1, 1.0)
    assert np.isclose(d, 1.0 + 0.5 * (2.0 + 0.5) - (1.0 + 0.5))
    phi0 = np.array([1.0, 0.0, 1.0])
    assert np.allclose(c.v, np.array([1.0, 2.0, 0.5]) + d / 2.0 * phi0)   # only active inputs change


def test_learn_off_changes_nothing():
    c = TDCritic(2)
    c.step(np.ones(2), 0.0)
    c.step(np.zeros(2), 1.0, learn=False)
    assert not c.v.any()


def test_conditioning_is_seeded():
    a, b = conditioning(999), conditioning(999)
    assert a["last"] == b["last"] and a["omission"] == b["omission"]
