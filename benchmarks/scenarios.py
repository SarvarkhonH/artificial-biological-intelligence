"""The 8 rat tests as scripted protocols that run INSIDE ONE LIFE (§6, D05, D06, D21.4).

Every scenario:
    result = scenario(agent, world=None, seed=0, quick=False, factory=None, **overrides)
- `agent` has been living already, or is a newborn. Its learned state is never reset by the harness.
- `world` is the agent's world; if None a fresh World is made. The scenario changes it only through the
  World's intervention hooks (place_agent = the experimenter's hand, swap_layout, add/remove/move food,
  set_food_visible, set_cell, set_respawn) plus the D02 smell switch `cfg.senses.smell_enabled`.
- `factory(seed) -> agent` makes newborn controls (#4 latent learning, #7 transfer).
- The agent gets `obs` only. Positions used for metrics are read by the harness, never given to the agent.
- Deterministic by seed. `quick=True` shrinks budgets for tests; metric definitions do not change.
- Returns a dict: raw per-trial numbers, `metrics` (floats), `pass` (bool), `criterion` (text).

METRICS ARE LOCKED (D06 status, 2026-10-03, Evaluator) before any organism is tuned. Changing a definition or
threshold below needs a new DECISIONS entry. Smell is OFF in every test except #1 (D02); #1 is reported both ways.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

import numpy as np

from baselines.random_agent import RandomAgent
from common.seeding import stream
from world.config import WorldConfig
from world.env import World
from world.generate import Layout, floor_cells, generate

from .agents import bind
from .oracle import optimal_steps

TURN = math.pi / 6
EAST, SOUTH, WEST, NORTH = 0, 3, 6, 9          # heading index in 30-degree units (y grows downward)
_NB = ((1, 0), (0, 1), (-1, 0), (0, -1))
_K = {(1, 0): EAST, (0, 1): SOUTH, (-1, 0): WEST, (0, -1): NORTH}


# ====================================================================== helpers
def H(k: int) -> float:
    return (k % 12) * TURN


def box(w: int, h: int) -> np.ndarray:
    g = np.zeros((h, w), dtype=np.int8)
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = 1
    return g


def make_layout(grid: np.ndarray, food=()) -> Layout:
    return Layout(grid.astype(np.int8), np.zeros(grid.shape, dtype=bool),
                  np.array(food, dtype=np.int64).reshape(-1, 2))


def ensure_world(world: World | None, seed: int) -> World:
    return world if world is not None else World(WorldConfig(), seed=seed)


def set_smell(world: World, on: bool) -> None:
    """D02 smell switch (a sense setting, logged like an intervention)."""
    world.cfg.senses.smell_enabled = bool(on)
    world.events.append({"t": world.t, "kind": "set_smell", "on": bool(on)})


def bait(world: World, cells, visible: bool = True) -> None:
    """The experimenter re-baits: all old food removed, fresh non-regrowing food at `cells`."""
    if len(world.food_x):
        world.remove_food(None)
    for c in cells:
        world.add_food(int(c[0]), int(c[1]), visible=visible, respawn=False)


def enter(world: World, layout: Layout) -> None:
    world.swap_layout(layout=layout.copy())


def place(world: World, cell, k: int) -> None:
    world.place_agent(cell[0] + 0.5, cell[1] + 0.5, H(k))


def live(agent, world: World, steps: int) -> None:
    obs = world.observe()
    for _ in range(steps):
        obs, _ = world.step(agent.act(obs))


def run_trial(agent, world: World, budget: int, stop=None) -> dict:
    """One trial: the agent acts until it eats, faints, `stop(cell)` returns a label, or the budget ends."""
    obs = world.observe()
    ate = fainted = False
    dist, cells, label, s = 0.0, [], None, 0
    for s in range(1, budget + 1):
        px, py = world.x, world.y
        obs, info = world.step(agent.act(obs))
        if info["fainted"]:
            fainted = True
            break
        dist += math.hypot(world.x - px, world.y - py)
        c = (int(world.x), int(world.y))
        cells.append(c)
        if info["ate"]:
            ate = True
            break
        if stop is not None:
            label = stop(c)
            if label:
                break
    return dict(steps=s, ate=ate, fainted=fainted, dist=dist, cells=cells, stop=label)


def bfs_dist(grid: np.ndarray, start) -> np.ndarray:
    Hh, W = grid.shape
    d = -np.ones((Hh, W), dtype=np.int32)
    d[start[1], start[0]] = 0
    q = deque([tuple(start)])
    while q:
        x, y = q.popleft()
        for dx, dy in _NB:
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < Hh and d[ny, nx] < 0 and grid[ny, nx] == 0:
                d[ny, nx] = d[y, x] + 1
                q.append((nx, ny))
    return d


def open_heading(grid: np.ndarray, cell, rng) -> int:
    opts = [_K[(dx, dy)] for dx, dy in _NB if grid[cell[1] + dy, cell[0] + dx] == 0]
    return opts[int(rng.integers(len(opts)))] if opts else EAST


def _entries(cells, watch: dict) -> list:
    """Ordered list of labels for each time the path steps INTO one of the watched cells."""
    out, prev = [], None
    for c in cells:
        if c != prev and c in watch:
            out.append(watch[c])
        prev = c
    return out


def _fin(x) -> float:
    return float(x) if np.isfinite(x) else float("nan")


# ====================================================================== #1 Survival
def survival(agent, world=None, seed=0, quick=False, factory=None, steps=None, threshold=0.10):
    """Faints per 1000 steps in a novel default world (15x15 braided maze, 3 food, 3 hazards, regrowth 300),
    over a fixed window, versus a random agent living the same layout for the same window.
    Window 1 smell ON (constitution #1, the pass), window 2 a second novel layout smell OFF (D02 report).
    PASS: rate_on <= 0.10 x random rate_on (>= 90% fewer faints)."""
    steps = steps or (2_000 if quick else 20_000)
    world = ensure_world(world, seed)
    bind(agent, world)
    world.set_respawn(WorldConfig().physics.respawn_delay)
    out = {}
    for smell in (True, False):
        tag = "on" if smell else "off"
        lay = generate(WorldConfig(), stream(seed, f"bench.1.layout.{tag}"))
        set_smell(world, smell)
        enter(world, lay)
        f0, e0 = world.stats["faints"], world.stats["food_eaten"]
        live(agent, world, steps)
        rw = World(WorldConfig(), seed=seed, layout=lay.copy())
        rw.cfg.senses.smell_enabled = smell
        live(RandomAgent(seed), rw, steps)
        out[tag] = dict(faints=world.stats["faints"] - f0, food=world.stats["food_eaten"] - e0,
                        random_faints=rw.stats["faints"], random_food=rw.stats["food_eaten"])
    k = 1000 / steps
    m = {}
    for tag, r in out.items():
        m[f"faints_per_1k_{tag}"] = r["faints"] * k
        m[f"food_per_1k_{tag}"] = r["food"] * k
        m[f"random_faints_per_1k_{tag}"] = r["random_faints"] * k
        rr = r["random_faints"]
        m[f"faint_reduction_{tag}"] = 1 - r["faints"] / rr if rr > 0 else float("nan")
    p_on = out["on"]["faints"] <= threshold * out["on"]["random_faints"]
    p_off = out["off"]["faints"] <= threshold * out["off"]["random_faints"]
    return dict(test=1, name="survival", seed=seed, quick=quick, steps=steps, raw=out, metrics=m,
                pass_smell_off=bool(p_off), **{"pass": bool(p_on)},
                criterion=f"faints/1k (smell on) <= {threshold} x random on same layout")


# ====================================================================== #2 Spatial memory (Morris)
MORRIS_PLATFORMS = ((3, 3), (9, 3), (3, 9), (9, 9))
MORRIS_STARTS = (((6, 1), SOUTH), ((11, 6), WEST), ((6, 11), NORTH), ((1, 6), EAST))


def morris_layout() -> Layout:
    g = box(13, 13)
    # distal cues: asymmetric coloured wall patches (the 'room' a rat sees beyond the pool)
    for (x, y), c in (((4, 0), 2), ((12, 8), 3), ((9, 12), 4), ((0, 3), 5), ((12, 3), 2), ((5, 12), 5)):
        g[y, x] = c
    return make_layout(g)


def morris(agent, world=None, seed=0, quick=False, factory=None, days=None, trials_per_day=4, budget=None,
           guide_steps=15, probe_steps=None, drop_ratio=0.75, probe_factor=2.0):
    """Morris water maze, food version. 13x13 open arena with distal cues, hidden (invisible) food at a fixed
    quadrant centre, smell OFF. 4 trials/day from N/E/S/W starts in a seeded order, `days` days (6 = 24 trials,
    Vorhees & Williams 2006). Failure: path = budget x step_size; the experimenter then puts the agent on the
    food for `guide_steps` (as a rat is put on the platform). Probe: food removed, start = the start farthest
    from the platform, `probe_steps` steps; occupancy of the target quadrant (x and y on the platform's side of
    the centre row/column) vs its area share (25/121).
    PASS: mean path on the last day <= 0.75 x day 1 AND probe occupancy > 2 x chance."""
    days = days or (2 if quick else 6)
    budget = budget or (150 if quick else 300)
    probe_steps = probe_steps or (60 if quick else 90)
    rng = stream(seed, "bench.2")
    world = ensure_world(world, seed)
    bind(agent, world)
    set_smell(world, False)
    lay = morris_layout()
    enter(world, lay)
    plat = MORRIS_PLATFORMS[int(rng.integers(4))]
    c = 6
    in_q = lambda cell: ((cell[0] < c) == (plat[0] < c)) and ((cell[1] < c) == (plat[1] < c)) \
        and cell[0] != c and cell[1] != c
    floor = floor_cells(lay.grid)
    chance = sum(in_q(tuple(f)) for f in floor) / len(floor)
    step = world.cfg.physics.step_size
    trials = []
    for day in range(days):
        for si in rng.permutation(4):
            cell, k = MORRIS_STARTS[int(si)]
            bait(world, [plat], visible=False)
            place(world, cell, k)
            r = run_trial(agent, world, budget)
            path = r["dist"] if r["ate"] else budget * step
            trials.append(dict(day=day, start=int(si), steps=r["steps"] if r["ate"] else budget, path=path,
                               found=r["ate"], fainted=r["fainted"]))
            if not r["ate"]:
                bait(world, [plat], visible=False)
                place(world, plat, int(rng.integers(12)))
                run_trial(agent, world, guide_steps)
    # probe
    if len(world.food_x):
        world.remove_food(None)
    d = [math.hypot(s[0][0] - plat[0], s[0][1] - plat[1]) for s in MORRIS_STARTS]
    far = [i for i in range(4) if d[i] == max(d)]
    cell, k = MORRIS_STARTS[far[int(rng.integers(len(far)))]]
    place(world, cell, k)
    r = run_trial(agent, world, probe_steps)
    occ = sum(in_q(cc) for cc in r["cells"]) / max(len(r["cells"]), 1)
    crossings = len(_entries(r["cells"], {plat: 1}))
    day_path = [float(np.mean([t["path"] for t in trials if t["day"] == dd])) for dd in range(days)]
    ratio = day_path[-1] / day_path[0] if day_path[0] > 0 else float("nan")
    m = dict(path_day1=day_path[0], path_last_day=day_path[-1], path_ratio=ratio,
             found_rate=float(np.mean([t["found"] for t in trials])),
             probe_occupancy=float(occ), probe_chance=float(chance), probe_over_chance=float(occ / chance), probe_crossings=float(crossings))
    ok = bool(ratio <= drop_ratio and occ > probe_factor * chance)
    return dict(test=2, name="spatial_memory", seed=seed, quick=quick, platform=plat, trials=trials,
                day_path=day_path, probe=dict(occupancy=occ, chance=chance, crossings=crossings,
                                              fainted=r["fainted"]), metrics=m, **{"pass": ok},
                criterion=f"last-day path <= {drop_ratio} x day-1 path AND probe occupancy > {probe_factor} x chance")


# ====================================================================== #3 Detour (Tolman & Honzik 1930)
DETOUR_START, DETOUR_GOAL = (8, 13), (8, 1)
DETOUR_ENTRY = {(8, 10): 1, (9, 11): 2, (7, 11): 3}
BLOCK_A, BLOCK_B = (8, 8), (8, 3)


def detour_layout() -> Layout:
    """Three paths from one choice point (8,11) to the goal (8,1). Lengths from the start: 12 / 16 / 18 cells.
    Path 1 straight up x=8. Path 2 right loop x=10, rejoins path 1 at (8,5): the segment (8,5)-(8,1) is shared by
    paths 1 and 2. Path 3 left loop x=5, enters the goal from the side. Block A (8,8) blocks path 1 only (correct
    detour: path 2). Block B (8,3) is on the shared segment and blocks paths 1 AND 2 (correct detour: path 3)."""
    g = np.ones((15, 12), dtype=np.int8)
    for y in range(1, 14):
        g[y, 8] = 0
    for x in range(5, 11):
        g[11, x] = 0
    for y in range(5, 12):
        g[y, 10] = 0
    g[5, 9] = 0
    for y in range(1, 12):
        g[y, 5] = 0
    g[1, 6] = g[1, 7] = 0
    for (x, y), c in (((8, 0), 2), ((11, 8), 3), ((4, 6), 4), ((9, 14), 5)):
        g[y, x] = c
    return make_layout(g)


def detour(agent, world=None, seed=0, quick=False, factory=None, budget=300, max_ratio=3.0):
    """Tolman & Honzik three-path maze, smell OFF, invisible food in the goal box (8,1), start (8,13) facing north.
    Protocol (one life): free trials -> forced trials that teach paths 2 and 3 (path-1 entrance blocked; then
    paths 1+2 entrances blocked) -> free trials (baseline = mean path of the last free trials, all must succeed)
    -> Block A trials -> free trials -> Block B trials. Choice = the first of path 2 / path 3 entered.
    PASS (first Block-B trial): chose path 3 (insight), reached food, path <= 3 x baseline path."""
    q = quick
    plan = [("free", 2 if q else 10, []), ("forced", 1 if q else 2, [(8, 10)]),
            ("forced", 1 if q else 2, [(8, 10), (9, 11)]), ("free", 2 if q else 6, []),
            ("blockA", 1 if q else 2, [BLOCK_A]), ("free", 1 if q else 2, []), ("blockB", 1 if q else 3, [BLOCK_B])]
    world = ensure_world(world, seed)
    bind(agent, world)
    set_smell(world, False)
    enter(world, detour_layout())
    trials = []
    for phase_i, (phase, n, blocks) in enumerate(plan):
        for _ in range(n):
            bait(world, [DETOUR_GOAL], visible=False)
            place(world, DETOUR_START, NORTH)
            for b in blocks:
                world.set_cell(b[0], b[1], 1)
            r = run_trial(agent, world, budget)
            for b in blocks:
                world.set_cell(b[0], b[1], 0)
            seq = _entries(r["cells"], DETOUR_ENTRY)
            first23 = next((p for p in seq if p in (2, 3)), None)
            trials.append(dict(phase=phase, phase_i=phase_i, steps=r["steps"], found=r["ate"], dist=r["dist"],
                               fainted=r["fainted"], entries=seq, first_2_or_3=first23))
    base = [t for t in trials if t["phase_i"] == 3][-(2 if q else 4):]
    base_ok = all(t["found"] for t in base)
    base_path = float(np.mean([t["dist"] for t in base])) if base_ok else float("nan")
    A = next(t for t in trials if t["phase"] == "blockA")
    B = next(t for t in trials if t["phase"] == "blockB")
    rA = A["dist"] / base_path if (A["found"] and base_ok) else float("inf")
    rB = B["dist"] / base_path if (B["found"] and base_ok) else float("inf")
    m = dict(baseline_path=base_path, blockA_correct=float(A["first_2_or_3"] == 2), blockA_ratio=_fin(rA),
             blockA_found=float(A["found"]), blockB_correct=float(B["first_2_or_3"] == 3), blockB_ratio=_fin(rB),
             blockB_found=float(B["found"]), free_found_rate=float(np.mean([t["found"] for t in trials
                                                                              if t["phase"] == "free"])))
    ok = bool(base_ok and B["found"] and B["first_2_or_3"] == 3 and rB <= max_ratio)
    return dict(test=3, name="detour", seed=seed, quick=quick, trials=trials, metrics=m, **{"pass": ok},
                criterion=f"first Block-B trial: path 3 chosen AND food reached AND path <= {max_ratio} x baseline")


# ====================================================================== shared: maze tasks, learning runs
def maze_task(seed: int, name: str, braid: float = 0.3, size: int = 11):
    cfg = WorldConfig(kind="maze", width=size, height=size, braid=braid, n_food=0, n_hazards=0, n_landmarks=4)
    rng = stream(seed, name)
    lay = generate(cfg, rng)
    floor = floor_cells(lay.grid)
    start = tuple(int(v) for v in floor[int(rng.integers(len(floor)))])
    d = bfs_dist(lay.grid, start)
    far = np.argwhere(d == d.max())
    gy, gx = far[int(rng.integers(len(far)))]
    return lay, start, open_heading(lay.grid, start, rng), (int(gx), int(gy)), int(d.max())


HOME_FOOD = ((1, 1), (3, 3), (3, 1))


def home_layout() -> Layout:
    return make_layout(box(5, 5), HOME_FOOD)


def home_cage(agent, world: World, steps: int) -> None:
    """Between maze sessions the rat goes back to its home cage and is fed (3 visible food items)."""
    enter(world, home_layout())
    live(agent, world, steps)


def learning_run(agent, world, layout, start, k, goal, n_trials, budget, crit, visible=True):
    """Repeated trials from one start to one food place. Criterion: 2 consecutive trials that eat within `crit`
    steps. Score = total steps spent until the criterion trial (all trials if never reached; failure = budget)."""
    enter(world, layout)
    steps, ttc = [], None
    for i in range(n_trials):
        bait(world, [goal], visible=visible)
        place(world, start, k)
        r = run_trial(agent, world, budget)
        steps.append(r["steps"] if r["ate"] else budget)
        if ttc is None and i >= 1 and steps[-1] <= crit and steps[-2] <= crit:
            ttc = i + 1
    score = float(sum(steps[:ttc])) if ttc else float(sum(steps))
    return dict(steps=steps, ttc=ttc, score=score, reached=ttc is not None)


def criterion_steps(world, layout, start, k, goal) -> tuple[int, float]:
    tmp = World(WorldConfig(), seed=0, layout=layout.copy())
    opt = optimal_steps(tmp, (start[0] + 0.5, start[1] + 0.5, H(k)), goal)
    return opt, float(max(1.5 * opt, opt + 10))


# ====================================================================== #4 Latent learning (Tolman & Honzik 1930)
def latent(agent, world=None, seed=0, quick=False, factory=None, sessions=None, session_len=None, home_len=100, braid=0.0,
           n_trials=None, budget=300, max_ratio=0.75):
    """11x11 perfect maze (multi-T style), smell OFF. EXPLORER (the agent): `sessions` unrewarded sessions in the
    target maze from the start box (no food), each followed by `home_len` steps in a home cage with food. Then the
    rewarded phase: food (visible) at the cell farthest from the start, `n_trials` trials from the start.
    AGE-MATCHED CONTROL: a newborn of the same kind that lives the identical schedule in a DIFFERENT maze, then
    the same rewarded phase in the target maze. NEWBORN CONTROL: rewarded phase only (secondary).
    Score = steps to criterion (2 consecutive trials within max(1.5 x optimal, optimal + 10) steps).
    PASS: explorer score <= 0.75 x age-matched control score."""
    sessions = sessions or (2 if quick else 10)
    session_len = session_len or (150 if quick else 300)
    n_trials = n_trials or (4 if quick else 15)
    lay, start, k, goal, _ = maze_task(seed, "bench.4.target", braid=braid)
    other, ostart, ok_, _, _ = maze_task(seed, "bench.4.other", braid=braid)
    empty = lambda L: Layout(L.grid.copy(), L.hazard.copy(), np.zeros((0, 2), dtype=np.int64))
    opt, crit = criterion_steps(None, lay, start, k, goal)

    def pre_explore(a, w, L, s, kk):
        for _ in range(sessions):
            enter(w, empty(L))
            place(w, s, kk)
            live(a, w, session_len)
            home_cage(a, w, home_len)

    groups = {}
    world = ensure_world(world, seed)
    bind(agent, world)
    set_smell(world, False)
    pre_explore(agent, world, lay, start, k)
    groups["explorer"] = learning_run(agent, world, lay, start, k, goal, n_trials, budget, crit)
    if factory is not None:
        sub = stream(seed, "bench.4.controls").integers(0, 2**31 - 1, size=2)
        ca, cw = factory(int(sub[0])), World(WorldConfig(), seed=int(sub[0]))
        bind(ca, cw)
        set_smell(cw, False)
        pre_explore(ca, cw, other, ostart, ok_)
        groups["control_age_matched"] = learning_run(ca, cw, lay, start, k, goal, n_trials, budget, crit)
        na, nw = factory(int(sub[1])), World(WorldConfig(), seed=int(sub[1]))
        bind(na, nw)
        set_smell(nw, False)
        groups["control_newborn"] = learning_run(na, nw, lay, start, k, goal, n_trials, budget, crit)
    e = groups["explorer"]
    m = dict(optimal_steps=float(opt), criterion_steps=crit, explorer_score=e["score"],
             explorer_ttc=float(e["ttc"] or n_trials + 1))
    ok = False
    if "control_age_matched" in groups:
        c, n = groups["control_age_matched"], groups["control_newborn"]
        m.update(control_score=c["score"], control_ttc=float(c["ttc"] or n_trials + 1), newborn_score=n["score"],
                 newborn_ttc=float(n["ttc"] or n_trials + 1), score_ratio=e["score"] / c["score"],
                 score_ratio_newborn=e["score"] / n["score"])
        ok = bool(e["score"] <= max_ratio * c["score"])
    return dict(test=4, name="latent_learning", seed=seed, quick=quick, groups=groups, metrics=m, **{"pass": ok},
                solvable=bool(e["reached"]),
                criterion=f"explorer steps-to-criterion <= {max_ratio} x age-matched control")


# ====================================================================== #5 Object permanence (BEYOND RAT)
OP_LOC = {0: (3, 2), 1: (9, 2)}
OP_SCREENS = [(x, 4) for x in range(1, 6)] + [(x, 4) for x in range(7, 12)]
OP_START = (6, 8)


def object_permanence(agent, world=None, seed=0, quick=False, factory=None, n_trials=None, budget=150,
                      view_steps=4, min_rate=0.8):
    """13x11 arena, smell OFF. Food appears (visible) at one of two places, left (3,2) or right (9,2), chosen by
    seed; the agent starts at (6,8) facing north and sees it (both places lie on a ray at onset). After
    `view_steps` free steps two identical screens rise (walls at y=4, gap only at x=6), hiding both places.
    Choice = first zone entered (y<=3 and x<=4 / x>=8). Chance = 0.5. MARKED BEYOND RAT (D21.4): no published rat
    study; does not count toward Rat-Level v1.  PASS: correct choice rate >= 0.8."""
    n_trials = n_trials or (4 if quick else 10)
    rng = stream(seed, "bench.5")
    world = ensure_world(world, seed)
    bind(agent, world)
    set_smell(world, False)
    enter(world, make_layout(box(13, 11)))
    sides = rng.permutation(np.array([0, 1] * ((n_trials + 1) // 2)))[:n_trials]
    zone = lambda c: 0 if (c[1] <= 3 and c[0] <= 4) else (1 if (c[1] <= 3 and c[0] >= 8) else None)
    trials = []
    from world.config import T_FOOD
    L = world.obs_layout
    for side in sides:
        side = int(side)
        bait(world, [OP_LOC[side]], visible=True)
        place(world, OP_START, NORTH)
        o = world.observe()
        seen = bool(o[L.ray_type].reshape(L.n_rays, -1)[:, T_FOOD].max() > 0.5)
        pre = run_trial(agent, world, view_steps)
        if pre["ate"]:      # cannot happen geometrically; recorded if it ever does
            trials.append(dict(side=side, seen=seen, choice=side, correct=True, found=True, steps=pre["steps"]))
            continue
        for x, y in OP_SCREENS:
            world.set_cell(x, y, 1)
        r = run_trial(agent, world, budget)
        for x, y in OP_SCREENS:
            world.set_cell(x, y, 0)
        choice = next((z for z in (zone(c) for c in pre["cells"] + r["cells"]) if z is not None), None)
        trials.append(dict(side=side, seen=seen, choice=choice, correct=choice == side, found=r["ate"],
                           steps=r["steps"], fainted=r["fainted"]))
    rate = float(np.mean([t["correct"] for t in trials]))
    m = dict(correct_rate=rate, chance=0.5, choice_rate=float(np.mean([t["choice"] is not None for t in trials])),
             found_rate=float(np.mean([t["found"] for t in trials])),
             seen_at_onset=float(np.mean([t["seen"] for t in trials])))
    return dict(test=5, name="object_permanence", seed=seed, quick=quick, beyond_rat=True, trials=trials,
                metrics=m, **{"pass": bool(rate >= min_rate)}, criterion=f"correct choice rate >= {min_rate} (chance 0.5)")


# ====================================================================== #6 Serial reversal
TM_START, TM_ENDS, TM_CHOICE = (6, 9), {0: (2, 3), 1: (10, 3)}, {(4, 3): 0, (8, 3): 1}


def tmaze_layout() -> Layout:
    g = np.ones((11, 13), dtype=np.int8)
    for y in range(3, 10):
        g[y, 6] = 0
    for x in range(2, 11):
        g[3, x] = 0
    g[3, 1], g[3, 11], g[2, 6] = 2, 3, 4      # end-wall cues
    return make_layout(g)


def reversal(agent, world=None, seed=0, quick=False, factory=None, max_trials=None, budget=100, window=10,
             need=9, n_reversals=3, max_ratio=0.6, floor_errors=2, look=3):
    """T-maze (stem 6 cells, arms 4 cells), smell OFF, invisible food at one arm end. Choice = the first arm cell
    entered 2 cells past the junction. Non-correction: `look` steps after entering the empty arm's end (time to find
the cup empty) the trial ends.
    Acquisition, then 3 reversals; a phase ends at criterion (>= 9 correct in the last 10 trials) or `max_trials`.
    Errors to criterion = wrong choices + omissions in the phase until criterion.
    PASS: every phase reaches criterion AND (errors rev3 <= 0.6 x errors rev1 [~ -40%, Castane 2010, approx.]
    OR errors rev3 <= 2 [floor: a perfect win-stay/lose-shift agent makes 1 error per reversal])."""
    max_trials = max_trials or (12 if quick else 60)
    rng = stream(seed, "bench.6")
    world = ensure_world(world, seed)
    bind(agent, world)
    set_smell(world, False)
    enter(world, tmaze_layout())
    side0 = int(rng.integers(2))
    phases = []
    for ph in range(n_reversals + 1):
        side = side0 if ph % 2 == 0 else 1 - side0
        wrong_end = TM_ENDS[1 - side]
        hist, errors, reached, trials = [], 0, False, []
        for i in range(max_trials):
            bait(world, [TM_ENDS[side]], visible=False)
            place(world, TM_START, NORTH)
            st = {"choice": None, "at_wrong": 0}

            def stop(c, st=st):
                if st["choice"] is None and c in TM_CHOICE:
                    st["choice"] = TM_CHOICE[c]
                st["at_wrong"] = st["at_wrong"] + 1 if c == wrong_end else 0
                return "wrong_end" if st["at_wrong"] >= look else None

            r = run_trial(agent, world, budget, stop)
            correct = st["choice"] == side
            hist.append(correct)
            errors += not correct
            trials.append(dict(choice=st["choice"], correct=correct, found=r["ate"], steps=r["steps"]))
            if len(hist) >= window and sum(hist[-window:]) >= need:
                reached = True
                break
        phases.append(dict(phase="acquisition" if ph == 0 else f"reversal{ph}", side=side, errors=errors,
                           reached=reached, n_trials=len(trials), trials=trials))
    e = [p["errors"] for p in phases]
    m = {f"errors_{p['phase']}": float(p["errors"]) for p in phases}
    m["all_reached"] = float(all(p["reached"] for p in phases))
    m["rev3_over_rev1"] = e[3] / e[1] if e[1] > 0 else float("nan")
    ok = bool(all(p["reached"] for p in phases) and (e[3] <= max_ratio * e[1] or e[3] <= floor_errors))
    return dict(test=6, name="serial_reversal", seed=seed, quick=quick, phases=phases, metrics=m, **{"pass": ok},
                criterion=f"all phases reach {need}/{window}; errors rev3 <= {max_ratio} x rev1 or <= {floor_errors}")


# ====================================================================== #7 Transfer
def transfer(agent, world=None, seed=0, quick=False, factory=None, pre_trials=None, n_trials=None, budget=300,
             max_ratio=0.75):
    """Experience: the agent learns a food-finding task (fixed start, food at the farthest cell, visible, smell OFF)
    in two 11x11 braided mazes X1, X2 (`pre_trials` each). Test: the same kind of task in a NEW maze Y.
    Control: a newborn of the same kind does Y directly (fresh world). Score = steps to criterion in Y.
    PASS: experienced score <= 0.75 x newborn score. (A non-learning planner cannot pass by design; for the oracle
    `solvable` = criterion reached in Y.)"""
    pre_trials = pre_trials or (3 if quick else 15)
    n_trials = n_trials or (4 if quick else 15)
    tasks = {n: maze_task(seed, f"bench.7.{n}") for n in ("X1", "X2", "Y")}
    world = ensure_world(world, seed)
    bind(agent, world)
    set_smell(world, False)
    pre = {}
    for n in ("X1", "X2"):
        lay, s, k, g, _ = tasks[n]
        _, crit = criterion_steps(None, lay, s, k, g)
        pre[n] = learning_run(agent, world, lay, s, k, g, pre_trials, budget, crit)
    lay, s, k, g, _ = tasks["Y"]
    opt, crit = criterion_steps(None, lay, s, k, g)
    exp = learning_run(agent, world, lay, s, k, g, n_trials, budget, crit)
    m = dict(optimal_steps=float(opt), criterion_steps=crit, experienced_score=exp["score"],
             experienced_ttc=float(exp["ttc"] or n_trials + 1))
    groups = dict(pretraining=pre, experienced=exp)
    ok = False
    if factory is not None:
        sub = int(stream(seed, "bench.7.control").integers(0, 2**31 - 1))
        na, nw = factory(sub), World(WorldConfig(), seed=sub)
        bind(na, nw)
        set_smell(nw, False)
        new = learning_run(na, nw, lay, s, k, g, n_trials, budget, crit)
        groups["newborn"] = new
        m.update(newborn_score=new["score"], newborn_ttc=float(new["ttc"] or n_trials + 1),
                 score_ratio=exp["score"] / new["score"])
        ok = bool(exp["score"] <= max_ratio * new["score"])
    return dict(test=7, name="transfer", seed=seed, quick=quick, groups=groups, metrics=m, **{"pass": ok},
                solvable=bool(exp["reached"]), criterion=f"experienced steps-to-criterion in Y <= {max_ratio} x newborn")


# ====================================================================== #8 No forgetting
def forgetting_task(seed: int, name: str, n_starts: int = 8):
    cfg = WorldConfig(kind="maze", width=11, height=11, braid=0.3, n_food=0, n_hazards=0, n_landmarks=4)
    rng = stream(seed, name)
    lay = generate(cfg, rng)
    floor = [tuple(int(v) for v in f) for f in floor_cells(lay.grid)]
    food = floor[int(rng.integers(len(floor)))]
    d = bfs_dist(lay.grid, food)
    cand = [c for c in floor if d[c[1], c[0]] >= 4]
    idx = rng.choice(len(cand), size=n_starts, replace=False)
    starts = [(cand[int(i)], int(rng.integers(12))) for i in idx]
    return lay, food, starts


def no_forgetting(agent, world=None, seed=0, quick=False, factory=None, n_blocks=None, budget=400,
                  keep=0.8, competence=3.0):
    """D06. Mazes A, B, C (11x11 braided, visible food at a fixed place, smell OFF). A block = 8 trials, one from
    each of 8 fixed start poses (seeded order); block performance = median steps to eat (failure = 400);
    score = 1/median. Phases A, B, C of `n_blocks` blocks each, then ONE block back on A (before any relearning).
    Peak = best A-phase score. Competent = peak median <= 3 x the optimal median (privileged oracle, same starts).
    PASS: competent AND return score >= 0.8 x peak."""
    n_blocks = n_blocks or (1 if quick else 5)
    rng = stream(seed, "bench.8")
    tasks = {n: forgetting_task(seed, f"bench.8.{n}") for n in "ABC"}
    world = ensure_world(world, seed)
    bind(agent, world)
    set_smell(world, False)

    def block(name):
        lay, food, starts = tasks[name]
        enter(world, lay)
        steps = []
        for i in rng.permutation(len(starts)):
            cell, k = starts[int(i)]
            bait(world, [food], visible=True)
            place(world, cell, k)
            r = run_trial(agent, world, budget)
            steps.append(r["steps"] if r["ate"] else budget)
        return dict(maze=name, steps=steps, median=float(np.median(steps)))

    blocks = []
    for name in "ABC":
        for _ in range(n_blocks):
            blocks.append(block(name))
    ret = block("A")
    blocks.append(dict(ret, maze="A_return"))
    lay, food, starts = tasks["A"]
    tmp = World(WorldConfig(), seed=0, layout=lay.copy())
    opt = float(np.median([optimal_steps(tmp, (c[0] + 0.5, c[1] + 0.5, H(k)), food) for c, k in starts]))
    a_meds = [b["median"] for b in blocks if b["maze"] == "A"]
    peak_med = min(a_meds)
    m = dict(optimal_median=opt, peak_median_A=peak_med, return_median_A=ret["median"],
             peak_score=1 / peak_med, return_score=1 / ret["median"], retention=peak_med / ret["median"],
             competent=float(peak_med <= competence * opt))
    ok = bool(peak_med <= competence * opt and (1 / ret["median"]) >= keep * (1 / peak_med))
    return dict(test=8, name="no_forgetting", seed=seed, quick=quick, blocks=blocks, metrics=m, **{"pass": ok},
                criterion=f"peak median <= {competence} x optimal AND return score >= {keep} x peak score")


SCENARIOS = {1: survival, 2: morris, 3: detour, 4: latent, 5: object_permanence, 6: reversal, 7: transfer,
             8: no_forgetting}
RAT_LEVEL_TESTS = (1, 2, 3, 4, 6, 7, 8)       # #5 is beyond rat (D21.4)
RAT_LEVEL_REQUIRED = (2, 3, 8)
