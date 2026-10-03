"""Biological validation #3 — the distal reward problem (Izhikevich 2007, Cerebral Cortex 17:2443, Fig. 1).

One excitatory synapse n1→n2 among ~80 000 plastic synapses is chosen. Every time n2 fires within 10 ms after
n1, dopamine is released 1–3 s LATER (thousands of unrelated spikes happen in between). Dopamine-gated STDP
must still find and strengthen exactly that synapse. Control: the same number of dopamine pulses at random
times (same total dopamine, no relation to n1→n2).

    python -m abi.distal_reward --minutes 60 --seeds 0 1 2
"""
from __future__ import annotations

import argparse
import multiprocessing as mp

import numpy as np

from common.runlog import new_run, write_json
from common.seeding import stream

CHUNK = 100          # ms; rewards come ≥ 1000 ms after the event, so chunking the loop is exact


def life(job) -> dict:
    seed, minutes, arm = job
    from abi.net import Network, Plasticity
    net = Network.random_cortex(seed=seed, plasticity=Plasticity())
    rng = stream(seed, f"distal.{arm}")
    exc_syn = np.nonzero(net.plastic)[0]
    k = int(exc_syn[rng.integers(len(exc_syn))])
    n1, n2 = int(net.syn_pre[k]), int(net.syn_post[k])
    T = minutes * 60_000
    pending: list[int] = []
    n1_last = -10_000
    events = rewards = 0
    trace = []
    rate_events = None
    for start in range(0, T, CHUNK):
        da = np.zeros(CHUNK)
        keep = []
        for r in pending:
            if start <= r < start + CHUNK:
                da[r - start] += 0.5
                rewards += 1
            elif r >= start + CHUNK:
                keep.append(r)
        pending = keep
        times, ids = net.run(CHUNK, da_pulse=da, thalamic=1, record_cap=20_000)
        for t, i in zip(times, ids):                       # in time order
            if i == n1:
                n1_last = int(t)
            elif i == n2 and 1 <= t - n1_last <= 10:
                events += 1
                if arm == "contingent":
                    pending.append(int(t) + int(rng.integers(1000, 3001)))
        if arm == "random" and start % 1000 == 0 and start > 0:
            # control: deliver dopamine at the rate the contingent arm would, but at random times
            rate = events / (start / 1000) if start else 0.0
            for _ in range(rng.poisson(rate)):
                pending.append(start + int(rng.integers(1000, 3001)))
        if start % 10_000 == 0:
            w_all = net.w[exc_syn]
            trace.append({"t_s": start / 1000, "w_target": float(net.w[k]),
                          "w_mean": float(w_all.mean()), "w_p99": float(np.percentile(w_all, 99)),
                          "rank_pct": float((w_all < net.w[k]).mean() * 100)})
    w_all = net.w[exc_syn]
    return {"seed": seed, "arm": arm, "synapse": k, "n1": n1, "n2": n2, "events": events, "rewards": rewards,
            "w_target": float(net.w[k]), "w_mean": float(w_all.mean()), "w_max_others": float(np.max(np.delete(w_all, np.searchsorted(exc_syn, k)))),
            "rank_pct": float((w_all < net.w[k]).mean() * 100), "energy": net.energy(), "trace": trace}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=int, default=60)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    jobs = [(s, args.minutes, arm) for s in args.seeds for arm in ("contingent", "random")]
    run = new_run("abi_distal_reward", vars(args))
    with mp.Pool(min(args.workers, len(jobs))) as p:
        res = p.map(life, jobs)
    write_json(run / "results.json", res)
    for r in sorted(res, key=lambda r: (r["arm"], r["seed"])):
        print(f"{r['arm']:10s} seed {r['seed']}  target w {r['w_target']:.2f}  rank {r['rank_pct']:.2f}%  "
              f"mean w {r['w_mean']:.2f}  max other {r['w_max_others']:.2f}  events {r['events']}  rewards {r['rewards']}  "
              f"rate {r['energy']['rate_hz_per_neuron']:.2f} Hz")
    print(run)


if __name__ == "__main__":
    main()
