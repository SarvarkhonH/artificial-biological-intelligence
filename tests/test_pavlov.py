"""Pavlovian conditioning (abi/pavlov.py): acquisition only when cue and needed food are paired, and
extinction that depends on tonic dopamine. Savings is NOT tested: it was not reproduced (see ROADMAP)."""
from dataclasses import replace

import pytest

from abi.pavlov import Config, life


@pytest.fixture(scope="module")
def lives():
    base = replace(Config(), seed=0, acq=60, ext=60, reacq=0)
    return {arm: life(replace(base, arm=arm, hunger=0.0 if arm == "sated" else 1.0))["summary"]
            for arm in ("paired", "unpaired", "sated", "no_tonic")}


def test_cue_paired_with_food_acquires_a_response(lives):
    acq = lives["paired"]["acq"]
    assert acq["last10_cr"] > 1.5 and acq["last10_cr"] > acq["first10_cr"] + 1.0


def test_unpaired_and_sated_controls_learn_nothing(lives):
    for arm in ("unpaired", "sated"):
        assert lives[arm]["acq"]["last10_cr"] < 0.7, arm
        assert lives["paired"]["acq"]["last10_cr"] > lives[arm]["acq"]["last10_cr"] + 1.0, arm


def test_extinction_needs_tonic_dopamine(lives):
    assert lives["paired"]["ext"]["last10_cr"] < 0.5                          # fades without food
    assert lives["no_tonic"]["ext"]["last10_cr"] > 1.5                        # persists without tonic DA
