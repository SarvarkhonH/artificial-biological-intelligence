"""Dopamine as a learned TD prediction error (research/PROTOCOL_TD_CRITIC.md, committed first: 98680b1).

TDCritic: linear TD(lambda) on a feature vector; the weight change is a three-factor rule
(presynaptic eligibility trace x global error). Rate level, not spiking neurons (stated in the protocol).

    delta_t = r_t + gamma V(s_t) - V(s_{t-1});  e = gamma lambda e + phi(s_{t-1});  v += alpha / |phi|^2 delta e

Q1 (Schultz check) runs here:
    python -m abi.td_critic --seeds 620 621 622                     # as registered: FAIL (RESULTS_TD_CRITIC.md)
    python -m abi.td_critic --seeds 623 624 625 --rule d1           # deviation D1
"""
from __future__ import annotations

import argparse

import numpy as np

from common.runlog import new_run, write_json
from common.seeding import stream

GAMMA, LAM, ALPHA = 0.99, 0.9, 0.03          # LIN's values (baselines/standard_learners.py); nothing tuned


class TDCritic:
    def __init__(self, n_in: int, gamma: float = GAMMA, lam: float = LAM, alpha: float = ALPHA):
        self.gamma, self.lam, self.alpha = gamma, lam, alpha
        self.v = np.zeros(n_in + 1)
        self.e = np.zeros(n_in + 1)
        self._phi = None                     # phi of the previous state
        self.n_updates = 0

    @staticmethod
    def features(x: np.ndarray) -> np.ndarray:
        return np.append(np.asarray(x, float), 1.0)

    def value(self, x: np.ndarray) -> float:
        return float(self.v @ self.features(x))

    def step(self, x: np.ndarray, r: float, learn: bool = True) -> float:
        """Observe state x reached with reward r; return delta (0 on the first call)."""
        phi = self.features(x)
        if self._phi is None:
            self._phi = phi
            return 0.0
        prev = self._phi
        delta = float(r + self.gamma * (self.v @ phi) - self.v @ prev)
        if learn:
            self.e *= self.gamma * self.lam
            self.e += prev
            self.v += self.alpha / float(prev @ prev) * delta * self.e
            self.n_updates += 1
        self._phi = phi
        return delta


# ------------------------------------------------------------------------------------------------ Q1: Schultz
CSC, REWARD_AT, TRIALS = 20, 10, 300


def conditioning(seed: int, rule: str = "v1") -> dict:
    """Cue at step 0, reward 1 at step REWARD_AT, ITI 20-40 steps; TRIALS paired trials, then one omission."""
    rng = stream(seed, "td_critic.q1.iti")
    critic = TDCritic(CSC)
    blank = np.zeros(CSC)

    def trial(rewarded: bool) -> dict:
        for _ in range(int(rng.integers(20, 41))):            # inter-trial interval: no stimulus
            critic.step(blank, 0.0)
        out = {}
        for k in range(CSC):
            x = blank.copy()
            x[k] = 1.0
            # reward arrives with the state that follows the reward step (r_t is the reward of entering s_t)
            r = 1.0 if (rewarded and k == REWARD_AT + 1) else 0.0
            d = critic.step(x, r)
            if k == 0:
                out["cue"] = d
            if k == REWARD_AT + 1:
                out["reward"] = d
        return out

    first = trial(True)
    last = first
    for _ in range(TRIALS - 1):
        last = trial(True)
    omit = trial(False)
    ref = first["reward"]
    checks = {"a_reward_gone": last["reward"] < 0.2 * ref,
              "c_omission_dip": omit["reward"] < -0.5 * ref}
    if rule == "v1":                                       # as registered (98680b1)
        checks["b_cue_burst"] = last["cue"] > 0.5 * ref
    else:                                                  # deviation D1 (PROTOCOL_TD_CRITIC.md)
        checks["b2_cue_transfer"] = last["cue"] > 0.2 and last["cue"] > 10 * last["reward"]
    return {"seed": seed, "rule": rule, "trial1": first, "last": last, "omission": omit, "checks": checks,
            "passes": all(checks.values()), "updates": critic.n_updates}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--rule", choices=("v1", "d1"), default="v1")
    a = ap.parse_args()
    run = new_run("td_critic_q1", vars(a), "")
    res = [conditioning(s, a.rule) for s in a.seeds]
    for r in res:
        f = lambda d: {k: round(v, 4) for k, v in d.items()}
        print(f"seed {r['seed']}: trial1 {f(r['trial1'])}  last {f(r['last'])}  omission {f(r['omission'])}  "
              f"checks {r['checks']}  pass {r['passes']}")
    n = sum(r["passes"] for r in res)
    print(f"Q1 pass on {n}/{len(res)} seeds -> {'PASS' if n == len(res) == 3 else 'FAIL'}")
    write_json(run / "results.json", res)
    print(run)


if __name__ == "__main__":
    main()
