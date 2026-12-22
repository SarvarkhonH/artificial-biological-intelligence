"""`dream`: DQN + a world model the creature learns itself, used for imagined practice (research/PROTOCOL_DREAM.md).

Each real step: 1 ordinary DQN update, 1 model update (predict the change of the recoded observation from the
observation and the action), then K_IMAG imagined updates: take remembered moments, imagine a random action there,
read the creature's own reward (energy gain, pain) off the imagined sensation, and learn from it.
"""
from __future__ import annotations

import numpy as np

from baselines.standard_learners import DQN, GAMMA
from world.config import N_ACTIONS


class Dream(DQN):
    K_IMAG, M_HIDDEN, M_START = 3, 256, 3_000

    def __init__(self, n_in: int, seed: int, L, lr: float = 1e-3, updates_per_step: float = 1.0):
        super().__init__(n_in, seed, lr=lr, updates_per_step=updates_per_step)
        from abi.agent_ba import D3
        torch = self.torch
        self.L, self.c = L, D3
        st = torch.random.get_rng_state()
        torch.manual_seed(int(self.rng.integers(2**31 - 1)))
        self.model = torch.nn.Sequential(torch.nn.Linear(n_in + N_ACTIONS, self.M_HIDDEN), torch.nn.ReLU(),
                                         torch.nn.Linear(self.M_HIDDEN, self.M_HIDDEN), torch.nn.ReLU(),
                                         torch.nn.Linear(self.M_HIDDEN, n_in))
        torch.random.set_rng_state(st)
        self.mopt = torch.optim.Adam(self.model.parameters(), lr=1e-3)
        self.eye = torch.eye(N_ACTIONS)
        self.model_loss, self.n_imag = float("nan"), 0

    def _predict(self, x, a):
        return (x + self.model(self.torch.cat([x, self.eye[a]], 1))).clamp(0.0, 1.0)

    def _reward(self, x, x2):
        """Reward("abi") on recoded observations: x[energy] is hunger = 1 - energy."""
        L, c, torch = self.L, self.c, self.torch
        prev, e = 1.0 - x[:, L.energy], 1.0 - x2[:, L.energy]
        gain = e - prev
        r = torch.where(gain > c.eat_thr, c.da_food * gain * (1.0 - prev), torch.zeros_like(gain))
        return r - c.da_pain * x2[:, L.pain].clamp(min=0.0)

    def _update(self) -> None:
        super()._update()                                              # the ordinary update from real experience
        torch = self.torch
        lo, hi = max(0, self.t - self.CAP), self.t - 1
        i = self.rng.integers(lo, hi, self.BATCH)
        x = torch.from_numpy(self.X[i % self.CAP])
        a = torch.from_numpy(self.A[i % self.CAP])
        xn = torch.from_numpy(self.X[(i + 1) % self.CAP])
        loss = torch.nn.functional.mse_loss(self._predict(x, a), xn)   # the world model: what comes next?
        self.mopt.zero_grad()
        loss.backward()
        self.mopt.step()
        self.model_loss = float(loss.detach())
        if self.t < self.M_START:
            return
        for _ in range(self.K_IMAG):                                   # practice in imagination
            x = torch.from_numpy(self.X[self.rng.integers(lo, hi, self.BATCH) % self.CAP])
            a = torch.from_numpy(self.rng.integers(0, N_ACTIONS, self.BATCH))
            with torch.no_grad():
                x2 = self._predict(x, a)
                best = self.net(x2).argmax(1, keepdim=True)
                y = self._reward(x, x2) + GAMMA * self.target(x2).gather(1, best).squeeze(1)
            q = self.net(x).gather(1, a[:, None]).squeeze(1)
            l2 = torch.nn.functional.smooth_l1_loss(q, y)
            self.opt.zero_grad()
            l2.backward()
            self.opt.step()
            self.n_imag += 1
