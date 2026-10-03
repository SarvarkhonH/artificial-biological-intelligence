"""Neuro-probes (D14): look for place cells and head-direction cells inside the organism's brain.

Uses the true position/heading (privileged) ONLY to analyse the brain from outside — exactly what a
neuroscientist does with a tracked rat and an electrode. Nothing here is ever fed to the organism.
"""
from __future__ import annotations

import math

import numpy as np

N_HEAD_BINS = 12


class NeuroProbe:
    """Accumulates unit activity by place and by heading over a window of the life."""

    def __init__(self, grid_shape: tuple[int, int], n_units: int):
        self.shape = grid_shape
        self.n_units = n_units
        self.reset()

    def reset(self) -> None:
        H, W = self.shape
        self.act_sum = np.zeros((H, W, self.n_units), np.float64)
        self.occ = np.zeros((H, W), np.int64)
        self.head_sum = np.zeros((N_HEAD_BINS, self.n_units), np.float64)
        self.head_occ = np.zeros(N_HEAD_BINS, np.int64)
        self.samples = 0

    def add(self, h: np.ndarray, x: float, y: float, heading: float) -> None:
        r = (h + 1.0) * 0.5                    # GRU state ∈ (-1, 1) → firing-rate-like ∈ (0, 1)
        cx, cy = int(x), int(y)
        self.act_sum[cy, cx] += r
        self.occ[cy, cx] += 1
        b = int(heading / (2 * math.pi) * N_HEAD_BINS) % N_HEAD_BINS
        self.head_sum[b] += r
        self.head_occ[b] += 1
        self.samples += 1

    def analyse(self, top: int = 6) -> dict:
        if self.samples < 1000:
            return {"ready": False, "samples": self.samples}
        occ = self.occ.astype(np.float64)
        visited = occ > 0
        p = occ[visited] / occ.sum()                            # occupancy probability per visited cell
        rate = self.act_sum[visited] / occ[visited][:, None]    # [cells, units]
        mean = (p[:, None] * rate).sum(0) + 1e-9
        ratio = rate / mean
        si = (p[:, None] * ratio * np.log2(np.maximum(ratio, 1e-9))).sum(0)   # Skaggs spatial information, bits
        # head-direction tuning: mean resultant length of the heading tuning curve
        hocc = np.maximum(self.head_occ, 1)[:, None]
        tune = self.head_sum / hocc
        ang = (np.arange(N_HEAD_BINS) + 0.5) * 2 * math.pi / N_HEAD_BINS
        tw = tune - tune.min(0, keepdims=True)
        vec = np.abs((tw * np.exp(1j * ang)[:, None]).sum(0)) / (tw.sum(0) + 1e-9)
        order = np.argsort(-si)[:top]
        H, W = self.shape
        maps = []
        for u in order:
            m = np.full((H, W), np.nan)
            m[visited] = rate[:, u]
            maps.append(np.round(np.nan_to_num(m, nan=-1.0), 4).tolist())
        hd_order = np.argsort(-vec)[:top]
        return {
            "ready": True, "samples": self.samples,
            "spatial_info": {"mean": float(si.mean()), "max": float(si.max()),
                             "units_over_0p1_bits": int((si > 0.1).sum()), "n_units": self.n_units},
            "place_units": [{"unit": int(u), "bits": float(si[u]), "map": maps[i]} for i, u in enumerate(order)],
            "head_units": [{"unit": int(u), "rvl": float(vec[u]), "tuning": tune[:, u].round(4).tolist()}
                           for u in hd_order],
            "head_rvl_mean": float(vec.mean()),
        }
