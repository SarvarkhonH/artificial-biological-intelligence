"""Reproducible random streams.

Every source of randomness gets its own named stream derived from one root seed, so
adding randomness in one place (e.g. the agent) never shifts another (e.g. the maze layout).
"""
from __future__ import annotations

import zlib

import numpy as np


def stream(seed: int, name: str) -> np.random.Generator:
    """Independent generator for (seed, name). Same inputs → same numbers, on every machine."""
    key = zlib.crc32(name.encode("utf-8"))
    return np.random.default_rng(np.random.SeedSequence([int(seed), key]))


def torch_seed(seed: int, name: str) -> int:
    """A 63-bit integer for torch.manual_seed derived the same way."""
    return int(stream(seed, "torch:" + name).integers(0, 2**63 - 1))
