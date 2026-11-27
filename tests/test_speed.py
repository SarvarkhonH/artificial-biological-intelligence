"""Checks for the speed test (research/PROTOCOL_EVO_FEASIBILITY.md, A4): correctness before any speed number."""
import numpy as np
import pytest

from benchmarks import speed

torch = pytest.importorskip("torch")


@pytest.mark.parametrize("size", ["maze", "bridge"])
def test_batched_float64_reproduces_the_current_code(size):
    r = speed.check(100, size)
    assert r["same_action"] == 100 and r["same_counts"] == 100 and r["max_weight_diff"] < 1e-9


def test_the_reference_brain_spikes_and_learns():
    size = speed.SIZES["maze"]
    ref = speed.RefBrain(size, 100)
    w0, rng, spikes = ref.weights(), np.random.default_rng(1), 0
    for _ in range(50):
        ref.step(*speed.draw_inputs(rng, size, ref.gain))
        spikes += int(ref.counts.sum())
    assert spikes > 0 and np.abs(ref.weights() - w0).max() > 0


def test_sizes_are_the_registered_ones():
    s = speed.SIZES
    assert (s["maze"].neurons, s["maze"].plastic) == (773, 64_800)
    assert s["x4"].plastic == 16 * s["maze"].plastic and s["maze"].plastic == 16 * s["quarter"].plastic
    assert (s["bridge"].neurons, s["bridge"].plastic) == (130, 3_200)


def test_organisms_in_a_batch_are_independent():
    """Organism 0 of a batch of 3 behaves exactly as the same organism alone (float64)."""
    size = speed.SIZES["quarter"]
    g = torch.Generator().manual_seed(0)
    w0 = torch.rand(3, size.nm, size.n_sens, generator=g, dtype=torch.float64) * 0.1
    gain = (0.8 + 0.4 * torch.rand(3, size.n_sens, generator=g, dtype=torch.float64)) * 20.0
    a = speed.Batched(size, 3, "cpu", "f64", w0=w0, gain=gain)
    b = speed.Batched(size, 1, "cpu", "f64", w0=w0[:1], gain=gain[:1])
    for i in range(30):
        da, tie = a.random_inputs()
        b.I_ext[:] = a.I_ext[:1]
        xa, xb = a.step(da, tie), b.step(da[:1], tie[:1])
        assert int(xa[0]) == int(xb[0])
    assert torch.equal(a.W[0], b.W[0])
