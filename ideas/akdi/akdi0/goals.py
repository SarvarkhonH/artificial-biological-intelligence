"""Maqsadlar. Faqat asboblar tanlangandan keyin chaqiriladi."""
from itertools import combinations, permutations

import networkx as nx
import numpy as np

from core import components


def independence(g):
    best = 0
    for s in range(1 << g.n):
        c = bin(s).count("1")
        if c > best and all(not (s >> v & 1) or not (g.adj[v] & s) for v in range(g.n)):
            best = c
    return best


def clique(g):
    best = 0
    for s in range(1 << g.n):
        c = bin(s).count("1")
        if c > best and all(not (s >> v & 1) or (s & ~g.adj[v]) == 1 << v
                            for v in range(g.n)):
            best = c
    return best


def chromatic(g):
    def ok(q):
        col = [-1] * g.n

        def rec(v):
            if v == g.n:
                return True
            # simmetriyani kesish: yangi rangdan ko'pi bilan bittasi
            for c in range(min(q, max(col[:v], default=-1) + 2)):
                if all(not (g.adj[v] >> w & 1) or col[w] != c for w in range(v)):
                    col[v] = c
                    if rec(v + 1):
                        return True
                    col[v] = -1
            return False
        return rec(0)
    q = 1
    while not ok(q):
        q += 1
    return q


def matching(g):
    return len(nx.max_weight_matching(g.to_nx(), maxcardinality=True))


def automorphisms(g):
    """Qisman joylashlarni kesib, barcha avtomorfizmlarni sanaydi."""
    img = [0] * g.n

    def rec(v, used):
        if v == g.n:
            return 1
        total = 0
        for x in range(g.n):
            if used >> x & 1:
                continue
            if all((g.adj[v] >> w & 1) == (g.adj[x] >> img[w] & 1) for w in range(v)):
                img[v] = x
                total += rec(v + 1, used | 1 << x)
        return total
    return rec(0, 0)


def planar(g):
    return nx.check_planarity(g.to_nx())[0]


def hamiltonian(g):
    if g.n < 3:
        return False
    for p in permutations(range(1, g.n)):
        path = (0,) + p + (0,)
        if all(g.adj[path[i]] >> path[i + 1] & 1 for i in range(g.n)):
            return True
    return False


def triangle_free(g):
    return not any(g.adj[a] >> b & 1 and g.adj[b] >> c & 1 and g.adj[a] >> c & 1
                   for a, b, c in combinations(range(g.n), 3))


def connected(g):
    return len(components(g.n, g.adj)) == 1


def has_cycle(g):
    return g.m > g.n - len(components(g.n, g.adj))


def small_diameter(g):
    if not connected(g):
        return False
    full = (1 << g.n) - 1
    for v in range(g.n):
        reach = 1 << v | g.adj[v]
        for w in range(g.n):
            if g.adj[v] >> w & 1:
                reach |= g.adj[w]
        if reach != full:
            return False
    return True


DEV = [
    ("boglangan", connected),
    ("ikki_bolakli", lambda g: nx.is_bipartite(g.to_nx())),
    ("sikl_bor", has_cycle),
]
FINAL = [
    ("xromatik>=4", lambda g: chromatic(g) >= 4),
    ("mustaqil>=4", lambda g: independence(g) >= 4),
    ("klik>=4", lambda g: clique(g) >= 4),
    ("moslashuv>=3", lambda g: matching(g) >= 3),
    ("avtomorfizm>=4", lambda g: automorphisms(g) >= 4),
    ("planar", planar),
    ("hamilton", hamiltonian),
    ("uchburchaksiz", triangle_free),
]
RESERVE = [
    ("artikulyatsiya", lambda g: any(True for _ in nx.articulation_points(g.to_nx()))),
    ("diametr<=2", small_diameter),
    ("juft_darajalar", lambda g: all(bin(a).count("1") % 2 == 0 for a in g.adj)),
]
CONTROL = ("nazorat_m", lambda g: 4 * g.m > g.n * (g.n - 1))


def labels(fn, graphs):
    return np.array([bool(fn(g)) for g in graphs])


def valid(y, pool, test):
    """Kam sinf: o'quv ro'yxatida >= 5, sinovda >= 20."""
    return (min(y[pool].sum(), (~y[pool]).sum()) >= 5
            and min(y[test].sum(), (~y[test]).sum()) >= 20)


def choose(main, reserve, graphs, pool, test):
    """Yaroqli maqsadlar va qarorlar jurnali. Zaxiralar berilgan tartibda ishlatiladi."""
    chosen, log, spare = [], [], list(reserve)
    for name, fn in main:
        while True:
            y = labels(fn, graphs)
            good = bool(valid(y, pool, test))
            log.append({"maqsad": name, "yaroqli": good,
                        "oquv_ha": int(y[pool].sum()), "oquv_soni": len(pool),
                        "sinov_ha": int(y[test].sum()), "sinov_soni": len(test)})
            if good:
                chosen.append((name, y))
                break
            if not spare:
                break
            name, fn = spare.pop(0)
    return chosen, log
