"""Evo-world v0: creatures live in a changing world; evolution shapes HOW they learn, life does the learning.

Outer loop (generations): evolution strategy over a genome = innate wiring + the plasticity rule itself.
Inner loop (one life): no evolution, no gradients. Synapses change by the genome's own local rule:
    dH = eta * m * (A*pre*post + B*pre + C*post + D),   m = the brain's own neuromodulator neuron
World: G x G grid. Food regrows near a hidden "home" spot; the home MOVES once mid-life, so a fixed reflex
cannot track it: only a creature that changes within its life can. The creature sees food only within radius R.

Everything is JAX, so thousands of lives run in parallel on a GPU (or slowly on CPU).

    python -m evo.world speed                      # steps per second on this machine
    python -m evo.world evolve --gens 30           # short smoke run (NOT evidence; no protocol yet)
"""
from __future__ import annotations

import argparse
import json
import time

import jax
import jax.numpy as jnp

G, R, T, N = 9, 2, 400, 32          # grid, view radius, life length, neurons
N_OBS, N_ACT = 8, 4                 # dx, dy, sees_food, x, y, energy, ate, bias
MOVES = jnp.array([[0, 1], [0, -1], [1, 0], [-1, 0]])

SHAPES = dict(w_in=(N, N_OBS), w0=(N, N), w_out=(N_ACT, N), w_mod=(N,), rule=(5,))
SIZES = {k: int(jnp.prod(jnp.array(s))) for k, s in SHAPES.items()}
GENOME = sum(SIZES.values())


def unpack(g):
    out, i = {}, 0
    for k, s in SHAPES.items():
        out[k] = g[i:i + SIZES[k]].reshape(s)
        i += SIZES[k]
    return out


def spawn_food(key, home):
    return jnp.clip(home + jax.random.randint(key, (2,), -1, 2), 0, G - 1)


def life(genome, key, plastic=True):
    """One creature, one life. Returns (food eaten before the switch, food eaten after it)."""
    p = unpack(genome)
    A, B, C, D, eta = p["rule"]
    k = jax.random.split(key, 6)
    home_a = jax.random.randint(k[0], (2,), 1, G - 1)
    home_b = (home_a + jax.random.randint(k[1], (2,), 3, G - 3)) % G        # a different place
    t_switch = jax.random.randint(k[2], (), T // 3, 2 * T // 3)
    pos = jax.random.randint(k[3], (2,), 0, G)
    state = (pos, spawn_food(k[4], home_a), jnp.zeros(N), jnp.zeros((N, N)), 1.0, 0.0, jnp.zeros(2))

    def step(state, inp):
        t, key = inp
        pos, food, h, hebb, energy, ate, eaten = state
        d = food - pos
        sees = (jnp.abs(d).max() <= R).astype(jnp.float32)
        obs = jnp.array([d[0] * sees / R, d[1] * sees / R, sees, pos[0] / G - 0.5, pos[1] / G - 0.5,
                         energy, ate, 1.0])
        h_new = jnp.tanh(p["w_in"] @ obs + (p["w0"] + hebb) @ h)
        m = jnp.tanh(p["w_mod"] @ h_new)                                    # neuromodulator: the brain's own
        dh = eta * m * (A * jnp.outer(h_new, h) + B * h[None, :] + C * h_new[:, None] + D)
        hebb = jnp.where(plastic, jnp.clip(hebb + dh, -1.0, 1.0), hebb)
        ka, kf = jax.random.split(key)
        act = jax.random.categorical(ka, 3.0 * (p["w_out"] @ h_new))
        pos = jnp.clip(pos + MOVES[act], 0, G - 1)
        ate = jnp.all(pos == food).astype(jnp.float32)
        home = jnp.where(t < t_switch, home_a, home_b)
        food = jnp.where(ate > 0, spawn_food(kf, home), food)
        food = jnp.where(t == t_switch, spawn_food(kf, home_b), food)       # the world changes
        energy = jnp.clip(energy - 0.01 + 0.2 * ate, 0.0, 1.0)
        eaten = eaten + ate * jnp.array([t < t_switch, t >= t_switch], dtype=jnp.float32)
        return (pos, food, h_new, hebb, energy, ate, eaten), None

    state, _ = jax.lax.scan(step, state, (jnp.arange(T), jax.random.split(k[5], T)))
    return state[-1]


def fitness(genome, keys, plastic=True):
    eaten = jax.vmap(lambda k: life(genome, k, plastic))(keys)             # (worlds, 2)
    return eaten.mean(0)


from functools import partial


@partial(jax.jit, static_argnums=(4, 5))
def generation(mean, key, sigma, lr, pop, worlds):
    """OpenAI-ES with antithetic noise and rank shaping. Fitness = food after the switch counts double."""
    kn, kw = jax.random.split(key)
    eps = jax.random.normal(kn, (pop // 2, GENOME))
    eps = jnp.concatenate([eps, -eps])
    keys = jax.random.split(kw, worlds)                                     # same worlds for all: fair ranking
    eaten = jax.vmap(lambda e: fitness(mean + sigma * e, keys))(eps)
    f = eaten[:, 0] + 2.0 * eaten[:, 1]
    ranks = jnp.argsort(jnp.argsort(f)) / (pop - 1) - 0.5
    return mean + lr / (pop * sigma) * (ranks @ eps), eaten.mean(0), eaten[jnp.argmax(f)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("speed", "evolve"))
    ap.add_argument("--pop", type=int, default=256)
    ap.add_argument("--worlds", type=int, default=8)
    ap.add_argument("--gens", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    print("devices", jax.devices(), "genome", GENOME, flush=True)
    key = jax.random.PRNGKey(a.seed)
    mean = 0.1 * jax.random.normal(key, (GENOME,))
    step = lambda m, k: generation(m, k, 0.1, 0.05, a.pop, a.worlds)
    t = time.perf_counter()
    mean1, *_ = step(mean, key)
    mean1.block_until_ready()
    print(f"compile + first generation {time.perf_counter() - t:.1f}s", flush=True)
    if a.stage == "speed":
        t = time.perf_counter()
        for i in range(3):
            m, *_ = step(mean, jax.random.fold_in(key, i))
            m.block_until_ready()
        dt = (time.perf_counter() - t) / 3
        n = a.pop * a.worlds * T
        print(json.dumps(dict(creature_steps_per_generation=n, seconds_per_generation=round(dt, 2),
                              steps_per_second=round(n / dt))))
        return
    log = []
    for g in range(a.gens):
        mean, avg, best = step(mean, jax.random.fold_in(key, g + 1))
        log.append([float(x) for x in avg])
        if g % 5 == 0 or g == a.gens - 1:
            print(f"gen {g:4d}  mean food before/after switch {avg[0]:.2f} / {avg[1]:.2f}   "
                  f"best {best[0]:.1f} / {best[1]:.1f}", flush=True)
    keys = jax.random.split(jax.random.PRNGKey(10_000 + a.seed), 256)       # worlds never seen in evolution
    on, off = fitness(mean, keys, True), fitness(mean, keys, False)
    print(f"final genome, 256 new worlds: plastic {on[0]:.2f} / {on[1]:.2f}   "
          f"same genome with plasticity OFF {off[0]:.2f} / {off[1]:.2f}")


if __name__ == "__main__":
    main()
