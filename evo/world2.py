"""Evo-world v2: creatures share one world and compete (research/PROTOCOL_EVO_WORLD2.md).

8 creatures per arena. 4 food sites with stock; one site is rich (regrows fast), three are poor; which one is rich
is random per life and changes once mid-life. Food is invisible; a creature eats one unit when it stands on a site
with stock, and what one eats the others cannot. So the best place depends on where the others are.
Activity is wiped every 30 steps; synapses are not. Brain and rule as v0/v1 (no gradients).

    python -m evo.world2 smoke                 # seed 900, 10 generations: crash and speed only
    python -m evo.world2 run --seeds 11 12 13  # the registered run
"""
from __future__ import annotations

import argparse
import json
import time
from functools import partial

import jax
import jax.numpy as jnp

from common.runlog import new_run, write_json

G, T, N, WIPE, K = 9, 400, 32, 30, 8
SITES = jnp.array([[2, 2], [2, 6], [6, 2], [6, 6]])
RICH_EVERY, POOR_EVERY, CAP = 2, 16, 3
N_OBS, N_ACT = 6, 4                 # x, y, on_site, ate, energy, bias
MOVES = jnp.array([[0, 1], [0, -1], [1, 0], [-1, 0]])
POP, WORLDS, SIGMA, LR = 256, 4, 0.1, 0.05

SHAPES = dict(w_in=(N, N_OBS), w0=(N, N), w_out=(N_ACT, N), w_mod=(N,), rule=(5,))
SIZES = {k: int(jnp.prod(jnp.array(s))) for k, s in SHAPES.items()}
GENOME = sum(SIZES.values())


def unpack(g):
    out, i = {}, 0
    for k, s in SHAPES.items():
        out[k] = g[i:i + SIZES[k]].reshape(s)
        i += SIZES[k]
    return out


def brain(g, plastic, obs, h, hebb, key):
    p = unpack(g)
    A, B, C, D, eta = p["rule"]
    h_new = jnp.tanh(p["w_in"] @ obs + (p["w0"] + hebb) @ h)
    m = jnp.tanh(p["w_mod"] @ h_new)
    dh = eta * m * (A * jnp.outer(h_new, h) + B * h[None, :] + C * h_new[:, None] + D)
    hebb = jnp.where(plastic, jnp.clip(hebb + dh, -1.0, 1.0), hebb)
    return jax.random.categorical(key, 3.0 * (p["w_out"] @ h_new)), h_new, hebb


def arena(genomes, plastic, key):
    """K creatures, one shared life. genomes (K, GENOME), plastic (K,) bool. Returns food (K, 3): before the
    switch, after it, total."""
    k = jax.random.split(key, 5)
    rich_a = jax.random.randint(k[0], (), 0, 4)
    rich_b = (rich_a + jax.random.randint(k[1], (), 1, 4)) % 4
    t_switch = jax.random.randint(k[2], (), 150, 251)
    pos = jax.random.randint(k[3], (K, 2), 0, G)
    state = (pos, jnp.zeros((K, N)), jnp.zeros((K, N, N)), jnp.ones(K), jnp.zeros(K), jnp.ones(4), jnp.zeros((K, 3)))

    def step(state, inp):
        t, key = inp
        pos, h, hebb, energy, ate, stock, eaten = state
        h = jnp.where(t % WIPE == 0, 0.0, h)
        site_of = jnp.argmax(jnp.all(SITES[None] == pos[:, None], axis=2), axis=1)        # (K,)
        on_site = jnp.any(jnp.all(SITES[None] == pos[:, None], axis=2), axis=1).astype(jnp.float32)
        obs = jnp.stack([pos[:, 0] / G - 0.5, pos[:, 1] / G - 0.5, on_site, ate, energy, jnp.ones(K)], axis=1)
        ks = jax.random.split(key, K + 1)
        act, h, hebb = jax.vmap(brain)(genomes, plastic, obs, h, hebb, ks[:K])
        pos = jnp.clip(pos + MOVES[act], 0, G - 1)
        rich = jnp.where(t < t_switch, rich_a, rich_b)
        grow = jnp.where(jnp.arange(4) == rich, t % RICH_EVERY == 0, t % POOR_EVERY == 0)
        stock = jnp.minimum(stock + grow, CAP)
        hit = jnp.all(SITES[None] == pos[:, None], axis=2)                                  # (K, 4)
        order = jax.random.permutation(ks[K], K)                                            # who eats first: luck
        ate = jnp.zeros(K)
        for j in range(K):
            c = order[j]
            s = jnp.argmax(hit[c])
            ok = hit[c].any() & (stock[s] >= 1)
            stock = stock.at[s].add(-ok.astype(jnp.float32))
            ate = ate.at[c].set(ok.astype(jnp.float32))
        energy = jnp.clip(energy - 0.01 + 0.2 * ate, 0.0, 1.0)
        win = jnp.array([t < t_switch, t >= t_switch, True], dtype=jnp.float32)
        return (pos, h, hebb, energy, ate, stock, eaten + ate[:, None] * win[None]), None

    state, _ = jax.lax.scan(step, state, (jnp.arange(T), jax.random.split(k[4], T)))
    return state[-1]


@partial(jax.jit, static_argnums=(2,))
def generation(mean, key, plastic):
    kn, kw = jax.random.split(key)
    eps = jax.random.normal(kn, (POP // 2, GENOME))
    eps = jnp.concatenate([eps, -eps])
    genomes = mean + SIGMA * eps
    flags = jnp.full((K,), plastic)

    def world(key):
        kp, ka = jax.random.split(key)
        perm = jax.random.permutation(kp, POP)                                              # random rivals
        food = jax.vmap(lambda g, kk: arena(g, flags, kk)[:, 2])(genomes[perm].reshape(POP // K, K, GENOME),
                                                                  jax.random.split(ka, POP // K))
        return jnp.zeros(POP).at[perm].set(food.reshape(POP))

    f = jax.vmap(world)(jax.random.split(kw, WORLDS)).mean(0)
    ranks = jnp.argsort(jnp.argsort(f)) / (POP - 1) - 0.5
    return mean + LR / (POP * SIGMA) * (ranks @ eps), f.mean()


def evolve(seed, plastic, gens):
    key = jax.random.PRNGKey(seed)
    mean = 0.1 * jax.random.normal(key, (GENOME,))
    curve = []
    for g in range(gens):
        mean, f = generation(mean, jax.random.fold_in(key, g + 1), plastic)
        curve.append(float(f))
        if g % 100 == 0 or g == gens - 1:
            print(f"  seed {seed} {'plastic' if plastic else 'fixed'} gen {g:4d} mean food {f:.1f}", flush=True)
    return mean, curve


@jax.jit
def duel(g_a, pl_a, g_b, pl_b, keys):
    """4 creatures of kind A against 4 of kind B in each arena; mean food per creature of each kind."""
    genomes = jnp.concatenate([jnp.tile(g_a, (K // 2, 1)), jnp.tile(g_b, (K // 2, 1))])
    flags = jnp.concatenate([jnp.full((K // 2,), pl_a), jnp.full((K // 2,), pl_b)])
    food = jax.vmap(lambda kk: arena(genomes, flags, kk))(keys)                              # (worlds, K, 3)
    return food[:, :K // 2].mean((0, 1)), food[:, K // 2:].mean((0, 1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("smoke", "run"))
    ap.add_argument("--seeds", type=int, nargs="+", default=[11, 12, 13])
    ap.add_argument("--gens", type=int, default=600)
    a = ap.parse_args()
    seeds, gens = ([900], 10) if a.stage == "smoke" else (a.seeds, a.gens)
    run = new_run(f"evo_world2_{a.stage}", vars(a), "")
    print("devices", jax.devices(), "genome", GENOME, flush=True)
    out = []
    for seed in seeds:
        t = time.perf_counter()
        test = jax.random.split(jax.random.PRNGKey(20_000 + seed), 256)
        row = dict(seed=seed)
        g_pl, row["curve_plastic"] = evolve(seed, True, gens)
        g_fx, row["curve_fixed"] = evolve(seed, False, gens)
        g_rand = 0.1 * jax.random.normal(jax.random.PRNGKey(seed), (GENOME,))
        f = lambda x: [round(float(v), 3) for v in x]
        on, off = duel(g_pl, True, g_pl, False, test)                # same genome: rule on vs rule off
        pl, fx = duel(g_pl, True, g_fx, False, test)                 # plastic-evolved vs fixed-evolved
        al, rd = duel(g_pl, True, g_rand, True, test)                # sanity: vs random genome
        row.update(P1_on=f(on), P1_off=f(off), P2_plastic=f(pl), P2_fixed=f(fx), vs_random=f(al), random=f(rd),
                   rule=f(unpack(g_pl)["rule"]), wall_s=time.perf_counter() - t)
        row["checks"] = dict(P1=bool(on[2] >= 1.2 * off[2]), P2=bool(pl[2] >= 1.2 * fx[2]))
        out.append(row)
        write_json(run / "results.json", out)
        print(json.dumps({k: v for k, v in row.items() if not k.startswith("curve")}), flush=True)
    print(run)


if __name__ == "__main__":
    main()
