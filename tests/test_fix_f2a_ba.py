"""Checks for research/PROTOCOL_FIX_F2A_BA.md: the imported B+A brain on the bridge F2a task, nothing new."""
import sys

import numpy as np
import pytest

from abi import bridge, fix_f2a_ba, fix_pairs
from abi.operant import Config


def test_registered_conditions():
    """Amendment A1: the 128-silent-channel brain, arm external only."""
    assert set(fix_f2a_ba.DECIDING) == {"BA/n0_j0", "BA/n0_j1", "BA/n0_j2"}
    assert fix_f2a_ba.CONDITIONS == [(f"BA/n0_j{j}", "external") for j in (0, 1, 2, 5)]
    assert all(fix_f2a_ba.SILENT[f"n0_j{j}"]["j"] == j for j in (0, 1, 2, 5))


def test_no_delay_is_the_f3_bench_life_ba_f3_n0():
    """A1: BA/n0_j0 reproduces fix_pairs' BA/F3_n0 life choice for choice (same brain, streams, silent channels)."""
    ref = fix_pairs.life((100, "BA", "F3_n0", "external"))
    got = fix_f2a_ba.life((100, "external", "BA/n0_j0"))
    for ph in ("learn", "reversal"):
        assert got["phases"][ph]["curve"] == ref["phases"][ph]["curve"]
        assert got["phases"][ph]["weights"] == ref["phases"][ph]["weights"]


@pytest.mark.parametrize("cond", ["base", "F2a_j2"])
def test_without_mechanisms_it_is_the_bridge_life(cond):
    ref = bridge.life((100, "external", cond))
    got = fix_f2a_ba.life((100, "external", "BA/" + cond, ()))
    for ph in ("learn", "reversal"):
        assert got["phases"][ph]["curve"] == ref["phases"][ph]["curve"]
        assert got["phases"][ph]["rewards"] == ref["phases"][ph]["rewards"]
        assert got["phases"][ph]["weights"] == ref["phases"][ph]["weights"]


def test_the_brain_is_the_imported_pair_brain():
    b = fix_pairs.Brain(Config(), 3, "external", n_extra=0, m=2, mechs=("B", "A"))
    assert b.mechs == frozenset({"B", "A"}) and b.nc == 2 * b.cfg.n_cue and b.m == 2
    r = fix_f2a_ba.life((100, "external", "BA/F2a_j2"))
    assert r["mechs"] == ["B", "A"] and r["noise_channels"] == []


def test_delay_is_the_bridge_delay():
    """The reward rule is bridge.RewardRule: with plasticity off, rewards match bridge F2a exactly."""
    ref = bridge.life((100, "off", "F2a_j2"))["phases"]["learn"]
    got = fix_f2a_ba.life((100, "off", "BA/F2a_j2"))["phases"]["learn"]
    assert got["rewards"] == ref["rewards"] and got["n_correct"] == ref["n_correct"]


def test_evaluation_seeds_are_guarded(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["fix_f2a_ba", "--seeds", "3"])
    with pytest.raises(SystemExit):
        fix_f2a_ba.main()
