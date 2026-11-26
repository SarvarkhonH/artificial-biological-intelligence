"""Checks for research/PROTOCOL_FIX_F2A_BA.md: the imported B+A brain on the bridge F2a task, nothing new."""
import sys

import numpy as np
import pytest

from abi import bridge, fix_f2a_ba, fix_pairs
from abi.operant import Config


def test_registered_conditions():
    assert set(fix_f2a_ba.DECIDING) == {"BA/base", "BA/F2a_j1", "BA/F2a_j2"}
    for arm in ("external", "on"):
        assert [c for c, a in fix_f2a_ba.CONDITIONS if a == arm] == ["BA/base", "BA/F2a_j1", "BA/F2a_j2", "BA/F2a_j5"]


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
