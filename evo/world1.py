"""Evo-world v1 (research/PROTOCOL_EVO_WORLD.md, af57b0c): invisible food, a good site that changes mid-life,
activity wiped every 30 steps. Only synapses can carry what the creature found out.

    python -m evo.world1 smoke                       # seed 900, 10 generations: crash and speed only
    python -m evo.world1 run --seeds 1 2 3           # the registered run
"""
from __future__ import annotations

import argparse
import json
import time
from functools import partial

import jax
import jax.numpy as jnp

from common.runlog import new_run, write_json

G, T, N, WIPE, REGROW = 11, 600, 32, 30, 4
SITES = jnp.array([[2, 2], [2, 8], [8, 2], [8, 8]])
N_OBS, N_ACT = 6, 4                 # x, y, on_site, ate, energy, bias
MOVES = jnp.array([[0, 1], [0, -1], [1, 0], [-1, 0]])
POP, WORLDS, GENS, SIGMA, LR = 256, 8, 300, 0.1, 0.05

SHAPES = dict(w_in=(N, N_OBS), w0=(N, N), w_out=(N_ACT, N), w_mod=(N,), rule=(5,))
SIZES = {k: int(jnp.prod(jnp.array(s))) for k, s in SHAPES.items()}
GENOME = sum(SIZES.values())


def unpack(g):
    out, i = {}, 0
    for k, s in SHAPES.items():
        out[k] = g[i:i + SIZES[k]].reshape(s)
        i += SIZES[k]
    return out


def life(genome, key, plastic):
    """One life. Returns food eaten in 4 windows: first 100 steps, 100 before the switch, 100 after it, last 100."""
    p = unpack(genome)
    A, B, C, D, eta = p["rule"]
    k = jax.random.split(key, 5)
    good_a = jax.random.randint(k[0], (), 0, 4)
    good_b = (good_a + jax.random.randint(k[1], (), 1, 4)) % 4               # always a different site
    t_switch = jax.random.randint(k[2], (), 250, 351)
    pos = jax.random.randint(k[3], (2,), 0, G)
    state = (pos, jnp.zeros(N), jnp.zeros((N, N)), 1.0, 0.0, REGROW, jnp.zeros(5))

    def step(state, inp):
        t, key = inp
        pos, h, hebb, energy, ate, since, eaten = state
        h = jnp.where(t % WIPE == 0, 0.0, h)                                  # activity does not last
        on_site = jnp.any(jnp.all(SITES == pos, axis=1)).astype(jnp.float32)
        obs = jnp.array([pos[0] / G - 0.5, pos[1] / G - 0.5, on_site, ate, energy, 1.0])
        h_new = jnp.tanh(p["w_in"] @ obs + (p["w0"] + hebb) @ h)
        m = jnp.tanh(p["w_mod"] @ h_new)
        dh = eta * m * (A * jnp.outer(h_new, h) + B * h[None, :] + C * h_new[:, None] + D)
        hebb = jnp.where(plastic, jnp.clip(hebb + dh, -1.0, 1.0), hebb)
        act = jax.random.categorical(key, 3.0 * (p["w_out"] @ h_new))
        pos = jnp.clip(pos + MOVES[act], 0, G - 1)
        good = SITES[jnp.where(t < t_switch, good_a, good_b)]
        ate = (jnp.all(pos == good) & (since >= REGROW)).astype(jnp.float32)
        since = jnp.where(ate > 0, 0, since + 1)
        energy = jnp.clip(energy - 0.01 + 0.2 * ate, 0.0, 1.0)
        win = jnp.array([t < 100, (t >= t_switch - 100) & (t < t_switch),
                         (t >= t_switch) & (t < t_switch + 100), t >= T - 100, True], dtype=jnp.float32)
        return (pos, h_new, hebb, energy, ate, since, eaten + ate * win), None

    state, _ = jax.lax.scan(step, state, (jnp.arange(T), jax.random.split(k[4], T)))
    return state[-1]                                                           # [first, pre, post, last, total]


def evaluate(genome, keys, plastic):
    return jax.vmap(lambda k: life(genome, k, plastic))(keys).mean(0)


@partial(jax.jit, static_argnums=(2,))
def generation(mean, key, plastic):
    kn, kw = jax.random.split(key)
    eps = jax.random.normal(kn, (POP // 2, GENOME))
    eps = jnp.concatenate([eps, -eps])
    keys = jax.random.split(kw, WORLDS)
    f = jax.vmap(lambda e: evaluate(mean + SIGMA * e, keys, plastic))(eps)[:, 4]
    ranks = jnp.argsort(jnp.argsort(f)) / (POP - 1) - 0.5
    return mean + LR / (POP * SIGMA) * (ranks @ eps), f.mean()


def evolve(seed: int, plastic: bool, gens: int):
    key = jax.random.PRNGKey(seed)
    mean = 0.1 * jax.random.normal(key, (GENOME,))
    curve = []
    for g in range(gens):
        mean, f = generation(mean, jax.random.fold_in(key, g + 1), plastic)
        curve.append(float(f))
        if g % 50 == 0 or g == gens - 1:
            print(f"  seed {seed} {'plastic' if plastic else 'fixed'} gen {g:3d} mean food {f:.1f}", flush=True)
    return mean, curve


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("smoke", "run"))
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    a = ap.parse_args()
    seeds, gens = ([900], 10) if a.stage == "smoke" else (a.seeds, GENS)
    run = new_run(f"evo_world1_{a.stage}", vars(a), "")
    print("devices", jax.devices(), "genome", GENOME, flush=True)
    ev = jax.jit(evaluate, static_argnums=(2,))
    out = []
    for seed in seeds:
        t = time.perf_counter()
        test = jax.random.split(jax.random.PRNGKey(10_000 + seed), 512)
        row = dict(seed=seed)
        g_pl, row["curve_plastic"] = evolve(seed, True, gens)
        g_fx, row["curve_fixed"] = evolve(seed, False, gens)
        g_rand = 0.1 * jax.random.normal(jax.random.PRNGKey(seed), (GENOME,))
        for name, g, pl in (("plastic_on", g_pl, True), ("plastic_off", g_pl, False),
                            ("fixed", g_fx, False), ("random", g_rand, True)):
            row[name] = [float(x) for x in ev(g, test, pl)]
        row["rule"] = [float(x) for x in unpack(g_pl)["rule"]]
        row["wall_s"] = time.perf_counter() - t
        on, off, fx = row["plastic_on"], row["plastic_off"], row["fixed"]
        row["checks"] = dict(P1=on[4] >= 1.2 * off[4], P2=on[4] >= 1.2 * fx[4],
                             P3=on[3] >= 0.8 * on[1], P4=on[1] > on[0])
        out.append(row)
        write_json(run / "results.json", out)
        print(json.dumps({k: v for k, v in row.items() if not k.startswith("curve")}), flush=True)
    print(run)


if __name__ == "__main__":
    main()
