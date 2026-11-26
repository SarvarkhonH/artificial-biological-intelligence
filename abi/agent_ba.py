"""Rung 1, deviation D3: the maze agent with B+A (research/PROTOCOL_RUNG1_WORLD.md, D3, committed 406fcec).

abi/agent.py's ABIAgent with
  * the configuration last tested in the maze (results/rung1_world/20261125-172421-d4-full), frozen here as
    code because evaluation seeds may not use --set, and
  * the two fix-bench mechanisms, each with the rule of research/PROTOCOL_FIX_F3.md and no new constant:
      B  after every world step, eligibility onto every non-chosen pool is set to 0
      A  after every world step, each motor neuron's plastic inputs are shifted by one common amount so their sum
         returns to its value at birth, then clipped to [0, w_max]

Arms: ba_intero (B+A, the hypothesis), ba_frozen (plasticity off; B and A then do nothing), d4_intero (no B+A).
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from abi.agent import ABIAgent, Config

D3 = replace(Config(), motor_bias=1.5, motor_sigma=0.5, motor_sigma_pool=5.0, w_inh=3.0, baseline_tau=500.0,
             a_minus=0.0, da_tonic=0.0, tau_c=200.0)
ARMS = {"ba_intero": ("abi_intero", True), "ba_frozen": ("abi_frozen", False), "d4_intero": ("abi_intero", False)}
# deviation D4 (7644c08): A's target = k x birth sum; "fix" holds it there, "ceil" only shifts down above it
D4_ARMS = {"ba_fix_k4": ("fix", 4.0), "ba_fix_k8": ("fix", 8.0), "ba_ceil_k8": ("ceil", 8.0), "ba_ceil_k32": ("ceil", 32.0)}
ARMS.update({name: ("abi_intero", True) for name in D4_ARMS})


class BAAgent(ABIAgent):
    def __init__(self, obs_layout, seed: int = 0, arm: str = "ba_intero"):
        if arm not in ARMS:
            raise ValueError(f"unknown arm {arm!r}; choose from {tuple(ARMS)}")
        base, self.ba = ARMS[arm]
        super().__init__(obs_layout, seed, base, D3)
        self.arm = arm
        net = self.net
        self._k = np.flatnonzero(net.plastic)
        self._post = net.syn_post[self._k] - self.n_sens          # motor neuron 0..n_mot-1
        self._post_pool = self.pool[self._post]
        self._n_in = np.bincount(self._post, minlength=self.n_mot).astype(float)
        self._s0 = np.bincount(self._post, weights=net.w[self._k], minlength=self.n_mot)
        self._mode, k = D4_ARMS.get(arm, ("fix", 1.0))
        self._target = k * self._s0

    def act(self, obs: np.ndarray) -> int:
        a = super().act(obs)
        if self.ba:
            net = self.net
            net.elig[self._k[self._post_pool != a]] = 0.0          # B
            s = np.bincount(self._post, weights=net.w[self._k], minlength=self.n_mot)
            gap = self._target - s
            if self._mode == "ceil":
                gap = np.minimum(gap, 0.0)                          # D4 ceil: only above the target
            net.w[self._k] = np.clip(net.w[self._k] + (gap / self._n_in)[self._post],
                                     0.0, self.cfg.w_max)          # A
        return a

    def report(self) -> dict:
        r = super().report()
        w = self.net.w[self._k]
        s = np.bincount(self._post, weights=w, minlength=self.n_mot)
        r.update(w_frac_at_zero=float((w <= 1e-6).mean()), sum_birth=float(self._s0.mean()),
                 sum_now_mean=float(s.mean()), sum_now_max=float(s.max()),
                 top5_share=float(np.mean([np.sort(w[self._post == j])[-5:].sum() / max(s[j], 1e-9)
                                           for j in range(self.n_mot)])))
        return r
