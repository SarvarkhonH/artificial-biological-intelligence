"""Checks for research/PROTOCOL_FIX_F2A.md: the only difference from the bridge brain is tau_c."""
import dataclasses
import sys

import numpy as np
import pytest

from abi import bridge, fix_f2a
from abi.operant import Config


def test_registered_conditions_and_constant():
    assert fix_f2a.TAU_C == 1000.0
    assert set(fix_f2a.DECIDING) == {"T/base", "T/F2a_j1", "T/F2a_j2"}
    assert [c for c, a in fix_f2a.CONDITIONS if a == "external"] == \
        ["T/F3_n8", "T/base", "T/F2a_j1", "T/F2a_j2", "T/F2a_j5"]
    assert [c for c, a in fix_f2a.CONDITIONS if a == "on"] == ["T/base", "T/F2a_j1", "T/F2a_j2", "T/F2a_j5"]


def test_only_tau_c_differs():
    a, b = dataclasses.asdict(Config()), dataclasses.asdict(fix_f2a.config())
    assert {k for k in a if a[k] != b[k]} == {"tau_c"} and b["tau_c"] == 1000.0
    x, y = bridge.Brain(Config(), 5, "external"), bridge.Brain(fix_f2a.config(), 5, "external")
    assert y.net.p.tau_c == 1000.0 and x.net.p.tau_c == 200.0
    for name in ("syn_pre", "syn_post", "w", "plastic", "a", "b", "c", "d"):
        assert np.array_equal(getattr(x.net, name), getattr(y.net, name)), name


@pytest.mark.parametrize("cond", ["base", "F2a_j2"])
def test_with_200ms_it_is_the_bridge_life(cond):
    """Same streams, same order: at tau_c = 200 ms the fix-bench life reproduces bridge.life choice for choice."""
    ref = bridge.life((100, "external", cond))
    got = fix_f2a.life((100, "external", "T/" + cond, 200.0))
    for ph in ("learn", "reversal"):
        assert got["phases"][ph]["curve"] == ref["phases"][ph]["curve"]
        assert got["phases"][ph]["rewards"] == ref["phases"][ph]["rewards"]
        assert got["phases"][ph]["weights"] == ref["phases"][ph]["weights"]


def test_longer_trace_changes_learning_but_not_the_task():
    """At 1000 ms the choices differ (plasticity sees a different trace) but the reward rule and cues do not."""
    a = fix_f2a.life((100, "external", "T/F2a_j2"))
    b = bridge.life((100, "external", "F2a_j2"))
    assert a["tau_c"] == 1000.0
    assert a["phases"]["learn"]["weights"] != b["phases"]["learn"]["weights"]
    off = bridge.life((100, "off", "F2a_j2"))["phases"]["learn"]
    assert off["trials"] == a["phases"]["learn"]["trials"] == 1000


def test_evaluation_seeds_are_guarded(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["fix_f2a", "--seeds", "3"])
    with pytest.raises(SystemExit):
        fix_f2a.main()
