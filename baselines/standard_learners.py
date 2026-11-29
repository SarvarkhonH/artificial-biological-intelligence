"""Standard learners used ONLY as measuring instruments (research/PROTOCOL_LEARNABILITY.md, 6449c45).

They are not ABI components: DQN uses backprop. Nothing under abi/ may import this file.
Both see exactly ABI's observation, with ABI's two recodings (closeness, hunger), and nothing else.
"""
from __future__ import annotations

import numpy as np

from common.seeding import stream, torch_seed
from world.config import N_ACTIONS

GAMMA = 0.99
EPS_END, EPS_STEPS = 0.05, 5_000


def encode(obs: np.ndarray, L) -> np.ndarray:
    """ABIAgent.act's recoding: closeness = 1 - distance, hunger = 1 - energy."""
    x = np.array(obs, dtype=np.float32)
    x[L.ray_dist] = 1.0 - x[L.ray_dist]
    x[L.energy] = 1.0 - x[L.energy]
    return x


def epsilon(t: int) -> float:
    return max(EPS_END, 1.0 - (1.0 - EPS_END) * t / EPS_STEPS)


class _Learner:
    """act(x) while learning; q(x) is read-only, so a checkpoint can be evaluated without changing the learner."""

    def __init__(self, n_in: int, seed: int):
        self.n_in, self.t = n_in, 0
        self.rng = stream(seed, f"learner.{type(self).__name__}")

    def q(self, x: np.ndarray) -> np.ndarray:
        raise NotImplementedError

    def act(self, x: np.ndarray) -> int:
        if self.rng.random() < epsilon(self.t):
            return int(self.rng.integers(N_ACTIONS))
        return int(np.argmax(self.q(x)))


class LinearSarsa(_Learner):
    """Linear Sarsa(lambda), accumulating traces, step size / squared feature norm. On-policy."""

    def __init__(self, n_in: int, seed: int, alpha: float = 0.03, lam: float = 0.9):
        super().__init__(n_in, seed)
        self.alpha, self.lam = alpha, lam
        self.w = np.zeros((N_ACTIONS, n_in + 1))
        self.e = np.zeros_like(self.w)
        self._next = None                       # the action already chosen for the next step (on-policy)

    def _phi(self, x):
        return np.append(x, 1.0)

    def q(self, x):
        return self.w @ self._phi(x)

    def act(self, x):
        if self._next is not None:
            a, self._next = self._next, None
            return a
        return super().act(x)

    def learn(self, x, a, r, x2, done) -> None:
        self.t += 1
        self._next = None
        a2 = super().act(x2)
        phi = self._phi(x)
        delta = r - self.w[a] @ phi + (0.0 if done else GAMMA * (self.w[a2] @ self._phi(x2)))
        self.e *= GAMMA * self.lam
        self.e[a] += phi
        self.w += self.alpha / (phi @ phi) * delta * self.e
        if done:
            self.e[:] = 0.0
        self._next = a2


class DQN(_Learner):
    """Double DQN: MLP 128-128, n-step returns, uniform replay, hard target updates (counted in gradient updates)."""
    BATCH, CAP, START, TARGET, N_STEP, HIDDEN = 64, 100_000, 1_000, 1_000, 5, 128

    def __init__(self, n_in: int, seed: int, lr: float = 1e-3, updates_per_step: float = 1.0):
        import torch
        super().__init__(n_in, seed)
        torch.set_num_threads(1)
        self.torch, self.ups, self.n_updates, self._debt = torch, updates_per_step, 0, 0.0
        gen_state = torch.random.get_rng_state()
        torch.manual_seed(torch_seed(seed, "learner.DQN"))
        make = lambda: torch.nn.Sequential(torch.nn.Linear(n_in, self.HIDDEN), torch.nn.ReLU(),
                                           torch.nn.Linear(self.HIDDEN, self.HIDDEN), torch.nn.ReLU(),
                                           torch.nn.Linear(self.HIDDEN, N_ACTIONS))
        self.net, self.target = make(), make()
        torch.random.set_rng_state(gen_state)
        self.target.load_state_dict(self.net.state_dict())
        self.opt = torch.optim.Adam(self.net.parameters(), lr=lr)
        # numpy views of the live parameters: Adam updates in place, so these are always current
        self._np = [p.detach().numpy() for p in self.net.parameters()]
        self.X = np.zeros((self.CAP, n_in), np.float32)
        self.A = np.zeros(self.CAP, np.int64)
        self.R = np.zeros(self.CAP, np.float32)
        self.D = np.zeros(self.CAP, bool)

    def q(self, x):
        w1, b1, w2, b2, w3, b3 = self._np
        h = np.maximum(w1 @ x + b1, 0.0)
        h = np.maximum(w2 @ h + b2, 0.0)
        return w3 @ h + b3

    def learn(self, x, a, r, x2, done) -> None:
        i = self.t % self.CAP
        self.X[i], self.A[i], self.R[i], self.D[i] = x, a, r, done
        self.t += 1
        if self.t < self.START:
            return
        self._debt += self.ups
        while self._debt >= 1.0:
            self._debt -= 1.0
            self._update()

    def sample(self, t0: np.ndarray):
        """n-step transitions that start at absolute steps t0. A faint cuts the return and the bootstrap."""
        ret = np.zeros(len(t0), np.float32)
        alive = np.ones(len(t0), bool)
        for k in range(self.N_STEP):
            j = (t0 + k) % self.CAP
            ret += np.where(alive, GAMMA ** k * self.R[j], 0.0).astype(np.float32)
            alive &= ~self.D[j]
        boot = np.where(alive, GAMMA ** self.N_STEP, 0.0).astype(np.float32)
        return self.X[t0 % self.CAP], self.A[t0 % self.CAP], ret, self.X[(t0 + self.N_STEP) % self.CAP], boot

    def _update(self) -> None:
        torch = self.torch
        # observations t0 .. t0 + N_STEP must all still be in the buffer
        lo, hi = max(0, self.t - self.CAP), self.t - self.N_STEP
        x, a, ret, xn, boot = map(torch.from_numpy, self.sample(self.rng.integers(lo, hi, self.BATCH)))
        with torch.no_grad():
            best = self.net(xn).argmax(1, keepdim=True)
            y = ret + boot * self.target(xn).gather(1, best).squeeze(1)
        loss = torch.nn.functional.smooth_l1_loss(self.net(x).gather(1, a[:, None]).squeeze(1), y)
        self.opt.zero_grad()
        loss.backward()
        self.opt.step()
        self.n_updates += 1
        if self.n_updates % self.TARGET == 0:
            self.target.load_state_dict(self.net.state_dict())
