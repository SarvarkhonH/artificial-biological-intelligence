"""Belgilar, oddiy modellar, namuna olish, bootstrap va qaror qoidasi."""
import numpy as np

N_TRAIN = 32
VARIANTS = ["log", "zichlik"]
MODELS = [("ridge", 0.1), ("ridge", 1.0), ("ridge", 10.0), ("knn", 1), ("knn", 3)]
BOOT_SEED = 12345
BOOT_N = 10_000
MARGIN = 0.05


def features(stage, tools, variant, ids=False):
    n, m = stage.n.astype(float), stage.m.astype(float)
    if variant == "log":
        cols = [np.log1p(n), np.log1p(m)]
        cols += [np.log1p(stage.values[:, j].astype(float)) for j in tools]
    else:
        cols = [n, 2 * m / n ** 2]
        cols += [stage.values[:, j] / n ** stage.patterns[j].k for j in tools]
    X = np.column_stack(cols)
    if ids:
        onehot = np.zeros((len(n), len(stage.sel)))
        onehot[stage.sel, np.arange(len(stage.sel))] = 1.0
        X = np.hstack([X, onehot])
    return X


def sample(y, pool, seed, goal_idx):
    """Har sinfdan 2 ta, qolgani sinfga qaramay. Usulga bog'liq emas."""
    rng = np.random.default_rng([seed, 7, goal_idx])
    first = np.concatenate([rng.choice(pool[y[pool] == c], 2, replace=False)
                            for c in (False, True)])
    rest = np.setdiff1d(pool, first)
    return np.sort(np.concatenate([first, rng.choice(rest, N_TRAIN - 4, replace=False)]))


def farthest_first(X, pool, seed):
    """R9: javoblarsiz, eng uzoq namunani tanlash."""
    Z = X[pool]
    sd = Z.std(axis=0)
    Z = (Z - Z.mean(axis=0))[:, sd > 1e-12] / sd[sd > 1e-12]
    rng = np.random.default_rng([seed, 9])
    chosen = [int(rng.integers(len(pool)))]
    dist = ((Z - Z[chosen[0]]) ** 2).sum(axis=1)
    while len(chosen) < N_TRAIN:
        d = dist.copy()
        d[chosen] = -1.0
        nxt = int(np.argmax(d))
        chosen.append(nxt)
        dist = np.minimum(dist, ((Z - Z[nxt]) ** 2).sum(axis=1))
    return np.sort(pool[chosen])


def predict(X, y, train, test, model):
    kind, par = model
    ytr = y[train]
    if ytr.all() or not ytr.any():
        return np.full(len(test), bool(ytr[0]))
    A, B = X[train], X[test]
    mu, sd = A.mean(axis=0), A.std(axis=0)
    use = sd > 1e-12
    A, B = (A - mu)[:, use] / sd[use], (B - mu)[:, use] / sd[use]
    if kind == "ridge":
        t = np.where(ytr, 1.0, -1.0)
        w = np.where(ytr, len(ytr) / (2 * ytr.sum()), len(ytr) / (2 * (~ytr).sum()))
        am, tm = np.average(A, axis=0, weights=w), np.average(t, weights=w)
        Ac = A - am
        coef = np.linalg.solve(Ac.T @ (Ac * w[:, None]) + par * np.eye(A.shape[1]),
                               Ac.T @ (w * (t - tm)))
        return (B - am) @ coef + tm >= 0
    d = ((B[:, None, :] - A[None, :, :]) ** 2).sum(axis=2)
    near = np.argsort(d, axis=1, kind="stable")[:, :par]
    return ytr[near].sum(axis=1) * 2 > par


def balanced_accuracy(y, p):
    return 0.5 * ((p[y]).mean() + (~p[~y]).mean())


def score(X, y, train, test, model):
    return float(balanced_accuracy(y[test], predict(X, y, train, test, model)))


def bootstrap(diff):
    diff = np.asarray(diff, dtype=float)
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(diff), size=(BOOT_N, len(diff)))
    lo, hi = np.quantile(diff[idx].mean(axis=1), [0.025, 0.975])
    return {"ortacha": float(diff.mean()), "quyi": float(lo), "yuqori": float(hi)}


def decide(main, control, n1):
    """main, control: R3 va ikkinchi raqibga qarshi farqlar; n1: AKDI - N1 farqi."""
    def wins(d):
        return d["ortacha"] >= MARGIN and d["quyi"] > 0
    if all(wins(d) for d in control):
        return "to'xtatildi va tekshiriladi"
    if all(wins(d) for d in main) and n1["quyi"] > 0:
        return "qo'llab-quvvatlandi"
    if any(d["yuqori"] < MARGIN for d in main):
        return "foydali ustunlik rad etildi"
    return "xulosa yo'q"
