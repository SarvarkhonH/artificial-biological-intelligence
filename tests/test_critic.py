"""Tests for abi/critic.py (protocol research/PROTOCOL_CRITIC.md)."""
import math

import numpy as np

from abi import bridge, critic, fix_pairs
from abi.operant import Config
from common.seeding import stream


def _drive(brain, seed, trials, j=2, silent_arg=True):
    sched, luck = stream(seed, "bridge.schedule"), stream(seed, "bridge.reward")
    rule = bridge.RewardRule(luck, 1.0, j, 1)
    out = []
    for _ in range(trials):
        cue = int(sched.integers(2))
        a = brain.choose(cue, np.zeros(bridge.N_BUILT, bool) if silent_arg else None)
        fed = rule.step(a == bridge.PHASES[0][2][cue])
        out.append((a, brain.outcome(fed)))
    return out


def test_fast_brain_with_kappa0_is_the_full_BA_brain():
    """Identical choices, dopamine and weights (active and silent) to fix_pairs.Brain(n_extra=128) over 120 trials."""
    seed = 100
    full = fix_pairs.Brain(Config(), seed, "external", n_extra=bridge.N_BUILT, m=2, mechs=("B", "A"))
    fast = critic.CriticBrain(Config(), seed, "external", kappa=0.0, eta=0.0)
    assert _drive(full, seed, 120) == _drive(fast, seed, 120)
    k = full._k
    pre = full.net.syn_pre[k]
    assert np.array_equal(full.net.w[k][pre < fast.nc], fast.net.w[fast._k])
    assert np.array_equal(full.net.w[k][pre >= fast.nc], fast._ws)
    assert not np.array_equal(fast._ws, stream(seed, "operant.wiring").uniform(0, 0.1, fast._ws.size + 3200)[3200:])


def test_critic_trace_and_update():
    b = critic.CriticBrain(Config(), 100, "external", kappa=1.0, eta=0.5)
    a = b.choose(0)
    assert b.ev[0, a] == 1.0 and b.ev.sum() == 1.0
    b.outcome(True)                                   # r_bar was 0: w += 0.5 * 1 * e
    assert math.isclose(b.wv[0, a], 0.5) and b.wv.sum() == 0.5
    assert math.isclose(b.r_bar, 1 / Config().baseline_tau)
    b.choose(1)
    assert math.isclose(b.ev[0, a], math.exp(-critic.TRIAL_MS / critic.TAU_V))


def test_value_enters_dopamine_signal():
    """kappa * V adds to the signal: same brain state, V = 1 vs V = 0, food absent."""
    sig = []
    for v in (0.0, 1.0):
        b = critic.CriticBrain(Config(), 100, "external", kappa=2.0, eta=0.0)
        b.wv[:] = v
        b.choose(0)
        sig.append(b.outcome(False))
    assert math.isclose(sig[1] - sig[0], Config().da_fixed * 2.0)


def test_eval_seeds_refused():
    import subprocess
    import sys
    r = subprocess.run([sys.executable, "-m", "abi.critic", "--seeds", "3", "--conds", "j0", "--arms", "BA"],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "0-9" in r.stderr
