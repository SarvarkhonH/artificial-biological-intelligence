"""PROTOKOL 10-bo'lim testlari. 7 nuqtali graflarning faqat soni tekshiriladi:
ularda o'lchov ham, maqsad ham hisoblanmaydi."""
import itertools

import networkx as nx
import numpy as np
import pytest

import core
import evaluate as ev
import goals
import run

S = core.from_edges(4, [(0, 1), (0, 2), (0, 3)])
U = core.from_edges(4, [(0, 1), (1, 2), (0, 2)])
K3 = core.from_edges(3, [(0, 1), (1, 2), (0, 2)])
P3 = core.from_edges(3, [(0, 1), (0, 2)])
C5 = core.from_edges(5, [(i, (i + 1) % 5) for i in range(5)])


def complete(n):
    return core.from_edges(n, list(itertools.combinations(range(n), 2)))


@pytest.fixture(scope="module")
def g6():
    return core.load_graphs(6)


@pytest.fixture(scope="module")
def dev(g6):
    return core.Stage(g6, 5)


def brute_hom(f, g):
    return sum(all(g.adj[p[a]] >> p[b] & 1 for a, b in f.edges())
               for p in itertools.product(range(g.n), repeat=f.n))


# ---------- hom ----------
def test_hom_examples():
    got = [core.hom(f, g)[0] for f in (K3, P3, S) for g in (S, U)]
    assert got == [0, 6, 12, 12, 30, 24]


def test_hom_vs_brute(g6):
    pats = [p.g for p in core.all_patterns(g6, 5)]
    rng = np.random.default_rng(0)
    for _ in range(80):
        f = pats[rng.integers(len(pats))]
        g = g6[rng.integers(len(g6))]
        cnt, visited = core.hom(f, g)
        assert cnt == brute_hom(f, g)
        assert visited >= max(cnt, g.n)


def test_visited_exact():
    # K3 -> K3: 3 + 6 + 6 joylash
    assert core.hom(K3, K3) == (6, 15)


# ---------- graflar ----------
def test_counts(g6, dev):
    assert len(g6) == 208 and len(core.load_graphs(5)) == 52
    assert len(core.load_graphs(7)) == 1252
    assert len(core.all_patterns(g6, 5)) == 29
    assert len(core.all_patterns(g6, 6)) == 141
    assert max(g.n for g in dev.graphs) == 6
    assert dev.n[dev.sel].max() == 5 and set(dev.n[dev.test]) == {6}


def test_canon_is_invariant(g6):
    codes = [(g.n, core.canon_code(g.n, g.adj)) for g in g6]
    assert len(set(codes)) == 208
    rng = np.random.default_rng(1)
    for i in rng.integers(len(g6), size=60):
        g = g6[i]
        p = rng.permutation(g.n)
        h = core.from_edges(g.n, [(int(p[a]), int(p[b])) for a, b in g.edges()])
        assert core.canon_code(h.n, h.adj) == codes[i][1]
        assert core.graph_from_code(*codes[i]).m == g.m


def test_wall():
    iso = nx.is_isomorphic
    s, u = S.to_nx(), U.to_nx()
    assert iso(nx.complement(s), u) and iso(nx.complement(u), s)
    k3 = nx.complete_graph(3)
    assert iso(nx.line_graph(s), k3) and iso(nx.line_graph(u), k3)
    assert (S.n, S.m) == (U.n, U.m) and not iso(s, u)


def test_u_quotients():
    parts = list(core.partitions(4))
    assert len(parts) == 15
    qs = [q for q in (core.quotient(U, p) for p in parts) if q]
    assert len(qs) == 4
    assert {(k, core.canon_code(k, a)) for k, a in qs} == {
        (4, core.canon_code(4, U.adj)), (3, core.canon_code(3, K3.adj))}


def test_partition_counts():
    assert [sum(1 for _ in core.partitions(k)) for k in range(1, 7)] == [1, 2, 5, 15, 52, 203]


def test_twin_key(g6):
    """n va m teng har bir tartiblangan juftlikda A ning bo'laklaridan biri ajratadi."""
    st = core.Stage(g6, 6)
    checked = 0
    for a in range(len(g6)):
        js = sorted({st.index[key] for _, key in st.quot(a) if key is not None})
        for b in range(len(g6)):
            if a != b and st.n[a] == st.n[b] and st.m[a] == st.m[b]:
                assert (st.values[a, js] != st.values[b, js]).any(), (a, b)
                checked += 1
    assert checked > 1000
    print("tekshirilgan tartiblangan juftliklar:", checked)


# ---------- usullar ----------
def methods():
    for name in core.SIMPLE:
        yield name, None
    for name in core.TUNED:
        for cfg in run.GRID:
            yield name, cfg


def test_limits_and_determinism(dev):
    for name, cfg in methods():
        for seed in (1, 2):
            a = run.select(dev, name, seed, cfg)
            b = run.select(dev, name, seed, cfg)
            a.pop("soniya"), b.pop("soniya")
            assert a == b, (name, cfg)
            assert len(a["asboblar"]) <= core.K_TOOLS and a["sarf"] <= dev.budget
            assert a["asboblar"], (name, cfg)


def test_budget(dev):
    total = int(dev.costs[dev.sel].sum())
    assert dev.budget == int(0.25 * total)
    mt = core.Meter(dev)
    mt.measure(0)
    once = mt.spent
    assert once == int(dev.costs[dev.sel, 0].sum())
    mt.measure(0)
    assert mt.spent == once and mt.seen == [0]
    with pytest.raises(core.OutOfBudget):
        mt.charge(dev.budget)
    assert mt.spent == once
    small = core.Meter(dev, reserve=dev.budget - 1)
    with pytest.raises(core.OutOfBudget):
        small.measure(0)
    assert small.seen == []


def test_tight_budget(dev):
    """Byudjet juda kichik bo'lsa, usullar xatosiz va chegarada to'xtaydi."""
    old = dev.budget
    try:
        for b in (0, 500, 3000, 20000):
            dev.budget = b
            for name, cfg in methods():
                assert run.select(dev, name, 3, cfg)["sarf"] <= b
    finally:
        dev.budget = old


def test_split_score():
    gid = np.array([0] * 8)
    fv = np.array([1, 1, 1, 2, 2, 2, 3, 4])
    keep = np.ones(8, dtype=bool)
    # 3 va 4 qiymatlar kam uchraydi; faqat 3*3 juftlik hisoblanadi
    assert core.split_score(gid, fv, keep) == (9, 28)
    keep[0] = False  # 1 qiymati endi 2 marta: ball yo'q
    assert core.split_score(gid, fv, keep) == (0, 21)
    # ID'ga o'xshash asbob ball olmaydi
    assert core.split_score(gid, np.arange(8), np.ones(8, dtype=bool)) == (0, 28)


def test_view():
    v = np.array([0, 1, 2, 3, 6, 7, 8])
    assert list(core.view(v, "taxminiy")) == [0, 1, 1, 2, 2, 3, 3]
    assert core.view(v, "aniq") is v


def test_unexplained():
    x = np.arange(10.0)
    assert core.unexplained(3 * x + 2, [x]) < 1e-12
    assert core.unexplained(np.ones(10), [x]) == 0.0
    assert core.unexplained(x ** 2, []) == pytest.approx(1.0)


def test_selection_does_not_import_goals():
    src = (run.ROOT / "core.py").read_text(encoding="utf-8")
    assert "import goals" not in src and "from goals" not in src


# ---------- maqsadlar ----------
def test_goals_known():
    k4, k33 = complete(4), core.from_edges(
        6, [(a, b) for a in range(3) for b in range(3, 6)])
    assert [goals.chromatic(g) for g in (S, K3, k4, C5, k33)] == [2, 3, 4, 3, 2]
    assert [goals.independence(g) for g in (S, K3, k4, C5, k33)] == [3, 1, 1, 2, 3]
    assert [goals.clique(g) for g in (S, K3, k4, C5, k33)] == [2, 3, 4, 2, 2]
    assert [goals.matching(g) for g in (S, K3, k4, C5, k33)] == [1, 1, 2, 2, 3]
    assert [goals.automorphisms(g) for g in (S, U, k4, C5, k33)] == [6, 6, 24, 10, 72]
    assert [goals.planar(g) for g in (complete(5), k33, k4)] == [False, False, True]
    assert [goals.hamiltonian(g) for g in (S, K3, C5, k33, complete(2))] == [
        False, True, True, True, False]
    assert [goals.triangle_free(g) for g in (S, U, C5)] == [True, False, True]
    assert [goals.has_cycle(g) for g in (S, U, C5)] == [False, True, True]
    assert [goals.connected(g) for g in (S, U)] == [True, False]
    assert [goals.small_diameter(g) for g in (S, U, C5)] == [True, False, True]
    path4 = core.from_edges(4, [(0, 1), (1, 2), (2, 3)])
    assert not goals.small_diameter(path4)


def test_goals_vs_networkx(g6):
    for g in g6:
        h = g.to_nx()
        assert goals.clique(g) == max(len(c) for c in nx.find_cliques(h))
        comp = core.Graph(g.n, [((1 << g.n) - 1) & ~a & ~(1 << i)
                                for i, a in enumerate(g.adj)])
        assert goals.independence(g) == goals.clique(comp)
        assert goals.connected(g) == nx.is_connected(h)
        assert goals.has_cycle(g) == (not nx.is_forest(h))
        assert goals.small_diameter(g) == (nx.is_connected(h) and nx.diameter(h) <= 2)
        assert (goals.chromatic(g) <= 2) == nx.is_bipartite(h)


def test_control_uses_only_n_m(g6):
    seen = {}
    for g in g6:
        v = goals.CONTROL[1](g)
        assert v == (g.m > g.n * (g.n - 1) / 4)
        assert seen.setdefault((g.n, g.m), v) == v


def test_goal_choice_rule(g6, dev):
    yes = ("hammasi", lambda g: True)
    ok = ("boglangan", goals.connected)
    chosen, log = goals.choose([yes], [yes, ok], dev.graphs, dev.sel, dev.test)
    assert [n for n, _ in chosen] == ["boglangan"]
    assert [r["yaroqli"] for r in log] == [False, False, True]
    assert goals.choose([yes], [], dev.graphs, dev.sel, dev.test)[0] == []
    y = np.zeros(200, dtype=bool)
    pool, test = np.arange(50), np.arange(50, 200)
    y[:5] = True
    y[50:70] = True
    assert goals.valid(y, pool, test)
    y[4] = False
    assert not goals.valid(y, pool, test)


# ---------- baholash ----------
def test_sample_and_pool(dev):
    y = goals.labels(goals.connected, dev.graphs)
    a = ev.sample(y, dev.sel, 5, 0)
    assert np.array_equal(a, ev.sample(y, dev.sel, 5, 0))
    assert len(set(a)) == 32 and set(a) <= set(dev.sel)
    assert y[a].sum() >= 2 and (~y[a]).sum() >= 2
    assert not np.array_equal(a, ev.sample(y, dev.sel, 6, 0))
    X = ev.features(dev, [0, 3], "log")
    b = ev.farthest_first(X, dev.sel, 5)
    assert len(set(b)) == 32 and set(b) <= set(dev.sel)


def test_balanced_accuracy_by_hand():
    y = np.array([1, 1, 1, 1, 0, 0], dtype=bool)
    p = np.array([1, 1, 1, 0, 0, 1], dtype=bool)
    assert ev.balanced_accuracy(y, p) == pytest.approx((0.75 + 0.5) / 2)


def test_models_learn_simple_rule():
    X = np.column_stack([np.linspace(-1, 1, 80), np.zeros(80)])
    y = X[:, 0] > 0
    train, test = np.arange(0, 80, 2), np.arange(1, 80, 2)
    for model in ev.MODELS:
        assert ev.score(X, y, train, test, model) > 0.9, model
    one = ev.predict(X, np.ones(80, dtype=bool), train, test, ("ridge", 1.0))
    assert one.all()


def test_features(dev):
    for v in ev.VARIANTS:
        X = ev.features(dev, [0], v)
        assert X.shape == (208, 3) and np.isfinite(X).all()
    Z = ev.features(dev, [], "log", ids=True)
    assert Z.shape == (208, 2 + 52)
    assert (Z[dev.sel, 2:].sum(axis=1) == 1).all() and (Z[dev.test, 2:] == 0).all()


def test_bootstrap_and_decision():
    c = ev.bootstrap([0.1] * 20)
    assert c["ortacha"] == pytest.approx(0.1) and c["quyi"] == pytest.approx(0.1)

    def d(m, lo, hi):
        return {"ortacha": m, "quyi": lo, "yuqori": hi}
    win, flat, wide = d(.07, .02, .12), d(0., -.02, .02), d(.04, -.02, .1)
    none = [flat, flat]
    assert ev.decide([win, win], none, win) == "qo'llab-quvvatlandi"
    assert ev.decide([win, win], none, flat) == "xulosa yo'q"
    assert ev.decide([win, flat], none, win) == "foydali ustunlik rad etildi"
    assert ev.decide([win, wide], none, win) == "xulosa yo'q"
    assert ev.decide([win, win], [win, win], win) == "to'xtatildi va tekshiriladi"
    assert ev.decide([win, win], [win, flat], win) == "qo'llab-quvvatlandi"


# ---------- to'liq yo'l: faqat dev graflarida, sun'iy javoblar bilan ----------
def test_pipeline_on_synthetic_labels(dev):
    rng = np.random.default_rng(4)
    fake = [(f"x{i}", rng.random(len(dev.graphs)) < 0.5) for i in range(2)]
    control = goals.labels(goals.CONTROL[1], dev.graphs)
    seeds = [1, 2, 3]
    cfg = ("aniq", 0.1)
    picks = {nm: {s: run.select(dev, nm, s, cfg if nm in core.TUNED else None) for s in seeds}
             for nm in ["AKDI", "R3", "N1", "N2", "N3", "R1"]}
    picks["R7"] = {s: {"asboblar": []} for s in seeds}
    picks["R8"] = {s: {"asboblar": []} for s in seeds}
    scores, per_goal, active = run.evaluate_all(dev, picks, fake, control, "log",
                                                ("ridge", 1.0), seeds)
    out = run.summarise(scores, ["R3", "R1"], seeds)
    assert out["hukm"] in {"qo'llab-quvvatlandi", "foydali ustunlik rad etildi",
                           "xulosa yo'q", "to'xtatildi va tekshiriladi"}
    assert all(0 <= v <= 1 for r in scores.values() for s in r.values() for v in s.values())
    assert set(active) == set(picks)


def test_final_guard():
    assert run.hashes().keys() == set(run.LOCKED)
    assert not (run.ROOT / "final_natija.json").exists()
