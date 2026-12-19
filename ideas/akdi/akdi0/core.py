"""AKDI-0 asosiy kodi: graflar, hom o'lchovi, birlashtirishlar va usullar.

Bu fayl maqsad javoblarini import qilmaydi va ishlatmaydi (PROTOKOL 3-bo'lim, OZGARISHLAR 1).
"""
import math
from functools import lru_cache
from itertools import permutations

import networkx as nx
import numpy as np
from numba import njit

EXPECTED = {1: 1, 2: 2, 3: 4, 4: 11, 5: 34, 6: 156, 7: 1044}
K_TOOLS = 8
BUDGET_FRACTION = 0.25
MAX_PAIRS = 20
CANDS_PER_PAIR = 5
SUPPORT = 3


# ---------- graflar ----------
class Graph:
    """Nuqtalar 0..n-1, qo'shnilar bitmask ko'rinishida."""

    def __init__(self, n, adj):
        self.n = n
        self.adj = tuple(int(a) for a in adj)
        self.m = sum(bin(a).count("1") for a in self.adj) // 2

    def edges(self):
        return [(i, j) for i in range(self.n) for j in range(i + 1, self.n)
                if self.adj[i] >> j & 1]

    def to_nx(self):
        g = nx.Graph()
        g.add_nodes_from(range(self.n))
        g.add_edges_from(self.edges())
        return g


def from_edges(n, edges):
    adj = [0] * n
    for a, b in edges:
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return Graph(n, adj)


def load_graphs(max_n):
    """1..max_n nuqtali atlas graflari. max_n dan kattalari saqlanmaydi."""
    out = []
    for g in nx.graph_atlas_g():
        n = g.number_of_nodes()
        if 1 <= n <= max_n:
            idx = {v: i for i, v in enumerate(sorted(g.nodes()))}
            out.append(from_edges(n, [(idx[a], idx[b]) for a, b in g.edges()]))
    counts = {}
    for g in out:
        counts[g.n] = counts.get(g.n, 0) + 1
    want = {n: c for n, c in EXPECTED.items() if n <= max_n}
    if counts != want:
        raise RuntimeError(f"graflar soni noto'g'ri: {counts}, kutilgan {want}")
    return out


# ---------- kanonik shakl ----------
@lru_cache(maxsize=None)
def _perm_table(k):
    return list(permutations(range(k)))


@lru_cache(maxsize=None)
def canon_code(k, adj):
    """Barcha o'rin almashtirishlar bo'yicha eng kichik chiziq kodi."""
    pairs = [(i, j) for i in range(k) for j in range(i + 1, k)]
    best = None
    for p in _perm_table(k):
        code = 0
        for i, j in pairs:
            code = code << 1 | (adj[p[i]] >> p[j] & 1)
        if best is None or code < best:
            best = code
    return best


def canon_cost(k):
    return math.factorial(k) * (k * (k - 1) // 2)


def graph_from_code(k, code):
    pairs = [(i, j) for i in range(k) for j in range(i + 1, k)]
    edges = [pr for t, pr in enumerate(pairs) if code >> (len(pairs) - 1 - t) & 1]
    return from_edges(k, edges)


def components(n, adj):
    seen, out = 0, []
    for s in range(n):
        if seen >> s & 1:
            continue
        comp, stack = 1 << s, [s]
        while stack:
            v = stack.pop()
            new = adj[v] & ~comp
            while new:
                low = new & -new
                comp |= low
                stack.append(low.bit_length() - 1)
                new ^= low
        seen |= comp
        out.append([v for v in range(n) if comp >> v & 1])
    return out


def induced(adj, verts):
    pos = {v: i for i, v in enumerate(verts)}
    return tuple(sum(1 << pos[w] for w in verts if adj[v] >> w & 1) for v in verts)


# ---------- hom ----------
def pattern_order(f):
    """0-nuqtadan BFS tartibi; har bir nuqta uchun oldingi qo'shnilar maskasi."""
    order, seen = [0], {0}
    for v in order:
        for w in range(f.n):
            if f.adj[v] >> w & 1 and w not in seen:
                seen.add(w)
                order.append(w)
    if len(order) != f.n:
        raise ValueError("asbob bog'langan bo'lishi kerak")
    pos = {v: i for i, v in enumerate(order)}
    back = np.zeros(f.n, dtype=np.int64)
    for v in order:
        for w in range(f.n):
            if f.adj[v] >> w & 1 and pos[w] < pos[v]:
                back[pos[v]] |= 1 << pos[w]
    return back


@njit(cache=False)
def _hom(back, k, adj, n):
    """(hom soni, ko'rilgan qisman va to'liq joylashlar soni)."""
    count = 0
    visited = 0
    image = np.zeros(k, dtype=np.int64)
    cand = np.zeros(k, dtype=np.int64)
    d = 0
    cand[0] = (1 << n) - 1
    while d >= 0:
        if cand[d] == 0:
            d -= 1
            continue
        low = cand[d] & -cand[d]
        cand[d] ^= low
        v = 0
        while (low >> v) & 1 == 0:
            v += 1
        image[d] = v
        visited += 1
        if d == k - 1:
            count += 1
            continue
        d += 1
        mask = (1 << n) - 1
        for p in range(d):
            if (back[d] >> p) & 1:
                mask &= adj[image[p]]
        cand[d] = mask
    return count, visited


def hom(f, g):
    return _hom(pattern_order(f), f.n, np.array(g.adj, dtype=np.int64), g.n)


# ---------- asboblar ----------
class Pattern:
    def __init__(self, g, code):
        self.g, self.k, self.e, self.code = g, g.n, g.m, code


def all_patterns(graphs, max_k):
    """3..max_k nuqtali barcha bog'langan graflar, kichikdan kattaga."""
    out = []
    for g in graphs:
        if 3 <= g.n <= max_k and len(components(g.n, g.adj)) == 1:
            code = canon_code(g.n, g.adj)
            out.append(Pattern(graph_from_code(g.n, code), code))
    out.sort(key=lambda p: (p.k, p.e, p.code))
    if len({(p.k, p.code) for p in out}) != len(out):
        raise RuntimeError("takrorlangan asbob")
    return out


def partitions(k):
    """Bo'linishlar (restricted growth strings)."""
    def rec(prefix, mx):
        if len(prefix) == k:
            yield tuple(prefix)
            return
        for b in range(mx + 2):
            yield from rec(prefix + [b], max(mx, b))
    yield from rec([0], 0)


def quotient(g, part):
    """Birlashtirilgan shakl; ilmoq chiqsa None."""
    q = max(part) + 1
    adj = [0] * q
    for a, b in g.edges():
        x, y = part[a], part[b]
        if x == y:
            return None
        adj[x] |= 1 << y
        adj[y] |= 1 << x
    return q, tuple(adj)


def quotient_components(g):
    """[(sarf, (k, kod) yoki None)] ketma-ketligi: xarajatni bosqichma-bosqich olish uchun."""
    steps = []
    for part in partitions(g.n):
        steps.append((g.n + g.m, None))
        q = quotient(g, part)
        if q is None:
            continue
        for verts in components(*q):
            if len(verts) >= 3:
                sub = induced(q[1], verts)
                steps.append((canon_cost(len(verts)), (len(verts), canon_code(len(verts), sub))))
    return steps


# ---------- bosqich ma'lumoti ----------
class Stage:
    """sel – tanlash graflari (n <= sel_max); qolganlari faqat baholash uchun."""

    def __init__(self, graphs, sel_max):
        self.graphs = graphs
        self.patterns = all_patterns(graphs, sel_max)
        self.index = {(p.k, p.code): i for i, p in enumerate(self.patterns)}
        self.sel = np.array([i for i, g in enumerate(graphs) if g.n <= sel_max])
        self.test = np.array([i for i, g in enumerate(graphs) if g.n > sel_max])
        self.n = np.array([g.n for g in graphs])
        self.m = np.array([g.m for g in graphs])
        G, P = len(graphs), len(self.patterns)
        self.values = np.zeros((G, P), dtype=np.int64)
        self.costs = np.zeros((G, P), dtype=np.int64)
        backs = [pattern_order(p.g) for p in self.patterns]
        for i, g in enumerate(graphs):
            adj = np.array(g.adj, dtype=np.int64)
            for j, p in enumerate(self.patterns):
                self.values[i, j], self.costs[i, j] = _hom(backs[j], p.k, adj, g.n)
        self.sel_cost = self.costs[self.sel].sum(axis=0)
        self.budget = int(BUDGET_FRACTION * int(self.sel_cost.sum()))
        self._quot = {}

    def quot(self, i):
        if i not in self._quot:
            self._quot[i] = quotient_components(self.graphs[i])
        return self._quot[i]


class OutOfBudget(Exception):
    pass


class Meter:
    """Faqat so'ralgan o'lchovni ko'rsatadi va xarajatni hisoblaydi."""

    def __init__(self, stage, reserve=0):
        self.st, self.spent, self.limit = stage, 0, stage.budget - reserve
        self.seen = []
        self._set = set()

    def charge(self, ops):
        if self.spent + ops > self.limit:
            raise OutOfBudget
        self.spent += int(ops)

    def measure(self, j):
        if j not in self._set:
            self.charge(int(self.st.sel_cost[j]))
            self._set.add(j)
            self.seen.append(j)
        return self.st.values[self.st.sel, j]


# ---------- guruh va ball ----------
def view(v, mode):
    if mode == "aniq":
        return v
    # floor(log2(1+v)) butun sonlarda aniq hisoblanadi
    return np.array([int(x + 1).bit_length() - 1 for x in v], dtype=np.int64)


def group_ids(stage, cols):
    keys = np.column_stack([stage.n[stage.sel], stage.m[stage.sel]] + list(cols))
    _, inv = np.unique(keys, axis=0, return_inverse=True)
    return np.asarray(inv).reshape(-1)


def largest_group(gid):
    """Eng katta guruh; tenglikda eng kichik indeksli graf bor guruh."""
    best = None
    for g in np.unique(gid):
        mem = np.flatnonzero(gid == g)
        if best is None or (-len(mem), mem[0]) < (-len(best), best[0]):
            best = mem
    return best


def pairs_in(gid):
    _, c = np.unique(gid, return_counts=True)
    return int((c * (c - 1) // 2).sum())


def split_score(gid, fv, keep):
    """(ball, keep ichidagi ajralmagan juftliklar soni)."""
    g, f = gid[keep], fv[keep]
    vals, cnt = np.unique(f, return_counts=True)
    ok = np.isin(f, vals[cnt >= SUPPORT])
    gs, fs = g[ok], f[ok]
    total = pairs_in(gs)
    if len(gs):
        _, same = np.unique(np.column_stack([gs, fs]), axis=0, return_counts=True)
        total -= int((same * (same - 1) // 2).sum())
    return total, pairs_in(g)


def unexplained(y, X):
    """Standartlashtirilgan y ning X (va erkin had) bilan tushuntirilmagan ulushi."""
    y = y - y.mean()
    tss = float(y @ y)
    if tss < 1e-12:
        return 0.0
    A = np.column_stack([np.ones(len(y))] + list(X))
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    r = y - A @ coef
    return float(r @ r) / tss


# ---------- usullar ----------
def _twin_search(stage, rng, mode, theta, source, rule="umumiy", reuse=True):
    """AKDI-0, N1-N3 (source: 'egizak'/'tasodifiy') va R3 (source: 'tartib')."""
    mt = Meter(stage)
    N = len(stage.sel)
    tools = []
    try:
        while len(tools) < K_TOOLS:
            cols = [view(stage.values[stage.sel, j], mode) for j in tools] if reuse else []
            gid = group_ids(stage, cols)
            accepted = False
            tried = set()
            for _ in range(MAX_PAIRS):
                mem = largest_group(gid)
                if len(mem) < 2:
                    return tools, mt
                a, b = sorted(int(x) for x in rng.choice(mem, 2, replace=False))
                if source == "tasodifiy":
                    same_n = np.flatnonzero(stage.n[stage.sel] == stage.n[stage.sel[a]])
                    a, b = sorted(int(x) for x in rng.choice(same_n, 2, replace=False))
                if source == "tartib":
                    cands = [j for j in range(len(stage.patterns))
                             if j not in tried and j not in tools][:CANDS_PER_PAIR]
                    if not cands:
                        return tools, mt
                else:
                    found = set()
                    for s in (a, b):
                        for ops, key in stage.quot(int(stage.sel[s])):
                            mt.charge(ops)
                            if key is not None:
                                found.add(stage.index[key])
                    cands = sorted(j for j in found
                                   if j not in tried and j not in tools)[:CANDS_PER_PAIR]
                keep = np.ones(N, dtype=bool)
                keep[[a, b]] = False
                for j in cands:
                    tried.add(j)
                    fv = view(mt.measure(j), mode)
                    mt.charge(N)
                    if rule == "juftlik":
                        good = fv[a] != fv[b]
                    else:
                        score, left = split_score(gid, fv, keep)
                        good = score > 0 and score >= theta * left
                    if good:
                        tools.append(j)
                        accepted = True
                        break
                if accepted:
                    break
            if not accepted:
                return tools, mt
    except OutOfBudget:
        pass
    return tools, mt


def akdi(stage, rng, mode, theta):
    return _twin_search(stage, rng, mode, theta, "egizak")


def r3(stage, rng, mode, theta):
    return _twin_search(stage, rng, mode, theta, "tartib")


def n1(stage, rng, mode, theta):
    return _twin_search(stage, rng, mode, theta, "tasodifiy")


def n2(stage, rng, mode, theta):
    return _twin_search(stage, rng, mode, theta, "egizak", rule="juftlik")


def n3(stage, rng, mode, theta):
    return _twin_search(stage, rng, mode, theta, "egizak", reuse=False)


def _take_order(stage, order):
    mt, tools = Meter(stage), []
    try:
        for j in order:
            if len(tools) == K_TOOLS:
                break
            mt.measure(int(j))
            tools.append(int(j))
    except OutOfBudget:
        pass
    return tools, mt


def r1(stage, rng):
    return _take_order(stage, range(len(stage.patterns)))


def r2(stage, rng):
    return _take_order(stage, rng.permutation(len(stage.patterns)))


def _measure_pool(stage):
    mt = Meter(stage)
    try:
        for j in range(len(stage.patterns)):
            mt.measure(j)
    except OutOfBudget:
        pass
    return mt


def r4(stage, rng):
    mt = _measure_pool(stage)  # OZGARISHLAR 2: tanlash hisobi tekin
    tools = []
    while len(tools) < min(K_TOOLS, len(mt.seen)):
        base = group_ids(stage, [stage.values[stage.sel, j] for j in tools])
        before, best, pick = pairs_in(base), 0, None
        for j in mt.seen:
            if j in tools:
                continue
            gid = group_ids(stage, [base, stage.values[stage.sel, j]])
            gain = before - pairs_in(gid)
            if gain > best:
                best, pick = gain, j
        if pick is None:
            tools += [j for j in mt.seen if j not in tools][:K_TOOLS - len(tools)]
            break
        tools.append(pick)
    return tools, mt


def _log_cols(stage, js):
    s = stage.sel
    return [np.log1p(stage.n[s]), np.log1p(stage.m[s])] + [
        np.log1p(stage.values[s, j]) for j in js]


def r5(stage, rng):
    mt = _measure_pool(stage)  # OZGARISHLAR 2
    tools = []
    while len(tools) < min(K_TOOLS, len(mt.seen)):
        X = _log_cols(stage, tools)
        best, pick = -1.0, None
        for j in mt.seen:
            if j in tools:
                continue
            u = unexplained(np.log1p(stage.values[stage.sel, j]), X)
            if u > best:
                best, pick = u, j
        tools.append(pick)
    return tools, mt


def r6(stage, rng):
    mt, tools = Meter(stage), []
    try:
        for j in range(len(stage.patterns)):
            if len(tools) == K_TOOLS:
                break
            v = np.log1p(mt.measure(j))
            if unexplained(v, _log_cols(stage, tools)) >= 0.001:
                tools.append(j)
    except OutOfBudget:
        pass
    return tools, mt


SIMPLE = {"R1": r1, "R2": r2, "R4": r4, "R5": r5, "R6": r6}
TUNED = {"AKDI": akdi, "R3": r3, "N1": n1, "N2": n2, "N3": n3}
