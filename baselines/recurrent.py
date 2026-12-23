"""`Recurrent`: a Q-learner with memory (a GRU hidden state it learns itself). Backprop: NOT an ABI component.

Nothing about the maze is written in: no step length, no turn angle, no grid, no coordinates, no path integration.
Each step the creature sees the recoded observation (closeness, hunger; as baselines.standard_learners.encode) and
feels its own last action; a GRU carries what it has seen so far, so two places that look the same can differ in
memory. Reward is the creature's own (energy gain when eating, pain), read off the observation as in
benchmarks.learnability.Reward("abi").

Learning (R2D2-style, small): uniform replay of sequences that start from the hidden state stored at the time,
BURN steps of burn-in without gradient, then double-Q with N_STEP returns on the next LEN steps, hard target
updates. Optional auxiliary loss (AUX > 0): predict the change of the next observation from hidden state + action.
The faint flag is never given: after a faint the creature simply sees a new place.
"""
from __future__ import annotations

import numpy as np

from baselines.standard_learners import GAMMA, encode, epsilon
from common.seeding import stream, torch_seed
from world.config import N_ACTIONS


class Recurrent:
    HIDDEN, EMBED = 96, 96
    BATCH, BURN, LEN, N_STEP = 16, 10, 20, 5
    START, TARGET, EVERY, LR, AUX = 1_000, 500, 2, 1e-3, 1.0
    CURIOUS = 0.0                                    # > 0: add own surprise (aux error / its running mean, <= 3)
    CAP = 30_000

    def __init__(self, L, seed: int, **over):
        import torch
        for k, v in over.items():                    # ablations / tests: Recurrent(L, seed, AUX=0.0, ...)
            assert hasattr(self, k), k
            setattr(self, k, v)
        torch.set_num_threads(1)
        self.torch, self.L, self.n_in = torch, L, L.size
        self.rng = stream(seed, "learner.Recurrent")
        from abi.agent_ba import D3
        self.c = D3
        nn = torch.nn
        st = torch.random.get_rng_state()
        torch.manual_seed(torch_seed(seed, "learner.Recurrent"))

        def make():
            return nn.ModuleDict(dict(
                enc=nn.Sequential(nn.Linear(self.n_in + N_ACTIONS, self.EMBED), nn.ReLU()),
                gru=nn.GRU(self.EMBED, self.HIDDEN, batch_first=True),
                q=nn.Sequential(nn.Linear(self.HIDDEN + self.EMBED, self.HIDDEN), nn.ReLU(),
                                nn.Linear(self.HIDDEN, N_ACTIONS)),
                aux=nn.Sequential(nn.Linear(self.HIDDEN + self.EMBED + N_ACTIONS, 128), nn.ReLU(),
                                  nn.Linear(128, self.n_in))))
        self.net, self.target = make(), make()
        torch.random.set_rng_state(st)
        self.target.load_state_dict(self.net.state_dict())
        self.opt = torch.optim.Adam(self.net.parameters(), lr=self.LR)
        self.eye = torch.eye(N_ACTIONS)
        self.X = np.zeros((self.CAP, self.n_in), np.float32)
        self.A = np.zeros(self.CAP, np.int64)        # action taken at step t
        self.R = np.zeros(self.CAP, np.float32)      # reward that followed it (seen at t + 1)
        self.H = np.zeros((self.CAP, self.HIDDEN), np.float32)   # hidden state BEFORE step t was taken in
        self.h = torch.zeros(1, 1, self.HIDDEN)
        self.t, self.n_updates, self.prev_a, self.prev_e = 0, 0, 0, None
        self.q_loss = self.aux_loss = float("nan")
        self.err_mean, self.prev_x, self.prev_f = 0.0, None, None

    # ------------------------------------------------------------------------------------------------- the pass
    def _run(self, net, x, a_prev, h0):
        """x [B,T,n_in], a_prev [B,T] -> features [B,T,HIDDEN+EMBED], last hidden."""
        e = net["enc"](self.torch.cat([x, self.eye[a_prev]], -1))
        out, h = net["gru"](e, h0)
        return self.torch.cat([out, e], -1), h

    def _reward(self, e: float, pain: float) -> float:
        """Reward("abi"): energy gain above the eating threshold, scaled by hunger; minus pain."""
        c, prev, r = self.c, self.prev_e, 0.0
        if e - prev > c.eat_thr:
            r += c.da_food * (e - prev) * (1.0 - prev)
        if pain > 0.0:
            r -= c.da_pain * pain
        return r

    def _surprise(self, obs) -> float:
        """How wrong was my own guess of this sensation? Relative to my usual error, so it fades as I learn."""
        if self.CURIOUS <= 0.0:
            return 0.0
        torch = self.torch
        with torch.no_grad():
            pred = self.net["aux"](torch.cat([self.prev_f, self.eye[self.prev_a]], -1)).numpy()
        err = float(np.mean((pred - (encode(obs, self.L) - self.prev_x)) ** 2))
        self.err_mean += 0.001 * (err - self.err_mean) if self.err_mean > 0 else err
        return self.CURIOUS * min(err / max(self.err_mean, 1e-8), 3.0)

    def act(self, obs) -> int:
        torch, L = self.torch, self.L
        e, pain = float(obs[L.energy]), float(obs[L.pain])
        if self.prev_e is not None:
            self.R[(self.t - 1) % self.CAP] = self._reward(e, pain) + self._surprise(obs)
            if self.t >= self.START and self.t % self.EVERY == 0:
                self._update()
        self.prev_e = e
        x = encode(obs, L)
        self.prev_x = x
        i = self.t % self.CAP
        self.X[i], self.H[i] = x, self.h[0, 0].numpy()
        with torch.no_grad():
            f, self.h = self._run(self.net, torch.from_numpy(x)[None, None], torch.tensor([[self.prev_a]]), self.h)
            q = self.net["q"](f)[0, 0]
            self.prev_f = f[0, 0]
        if self.rng.random() < epsilon(self.t):
            a = int(self.rng.integers(N_ACTIONS))
        else:
            a = int(q.argmax())
        self.A[i], self.prev_a = a, a
        self.t += 1
        return a

    # ----------------------------------------------------------------------------------------------- learning
    def _update(self) -> None:
        torch, F = self.torch, self.torch.nn.functional
        B, U, T, n = self.BATCH, self.BURN, self.LEN, self.N_STEP
        S = U + T + n                                 # steps t0 .. t0+S-1 ; rewards of all of them are known
        lo, hi = max(1, self.t - self.CAP + 1), self.t - S
        if hi <= lo:
            return
        t0 = self.rng.integers(lo, hi, B)
        idx = (t0[:, None] + np.arange(S)[None]) % self.CAP
        x = torch.from_numpy(self.X[idx])
        a = torch.from_numpy(self.A[idx])
        a_prev = torch.from_numpy(self.A[(idx - 1) % self.CAP])
        r = torch.from_numpy(self.R[idx])
        h0 = torch.from_numpy(self.H[idx[:, 0]])[None]
        with torch.no_grad():
            _, hb = self._run(self.net, x[:, :U], a_prev[:, :U], h0)          # burn-in
            ft, _ = self._run(self.target, x, a_prev, h0)
            qt = self.target["q"](ft[:, U + n:])                              # steps U+n .. S-1
        f, _ = self._run(self.net, x[:, U:], a_prev[:, U:], hb)               # steps U .. S-1
        q = self.net["q"](f)
        ret = sum(GAMMA ** k * r[:, U + k:U + k + T] for k in range(n))
        with torch.no_grad():
            best = q[:, n:].argmax(-1, keepdim=True)
            y = ret + GAMMA ** n * qt.gather(-1, best).squeeze(-1)
        loss = F.smooth_l1_loss(q[:, :T].gather(-1, a[:, U:U + T, None]).squeeze(-1), y)
        self.q_loss = float(loss.detach())
        if self.AUX > 0.0:                            # what will I sense next, given what I remember and do?
            pred = self.net["aux"](torch.cat([f[:, :-1], self.eye[a[:, U:-1]]], -1))
            aux = F.mse_loss(pred, x[:, U + 1:] - x[:, U:-1])
            self.aux_loss = float(aux.detach())
            loss = loss + self.AUX * aux
        self.opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.net.parameters(), 10.0)
        self.opt.step()
        self.n_updates += 1
        if self.n_updates % self.TARGET == 0:
            self.target.load_state_dict(self.net.state_dict())
