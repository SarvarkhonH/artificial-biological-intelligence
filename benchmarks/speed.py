"""Speed test: how many organism-world-steps per second (OWS/s) on this hardware?

Protocol: research/PROTOCOL_EVO_FEASIBILITY.md, Part A, with the owner's decision of 2026-11-27 (section 8).
Measurement code only. No learning result is drawn from it; no genome, mutation or reproduction.

Implementations
  ref    the current ABI code, unchanged: abi.net.Network wired as abi/agent.py does, with the B and A steps of
         abi/agent_ba.py. One organism per object, organisms stepped one after another.
  torch  one batched program for P organisms (dense sensory -> motor weights), on CPU or GPU.

    python -m benchmarks.speed check                       # torch (float64, P=1) against ref, before any timing
    python -m benchmarks.speed a0                          # the real maze and bridge lives, code unchanged
    python -m benchmarks.speed point --impl torch --device cuda --size maze --P 1000
    python -m benchmarks.speed sweep --gpu-python <path to the CUDA environment's python>
"""
from __future__ import annotations

import argparse
import ctypes
import json
import math
import subprocess
import sys
import time
from dataclasses import dataclass

import numpy as np

STEP_MS = 20
ACTIVE = 155 / 648            # share of sensory neurons driven in a world step (maze logs: about 155 of 648)
P_DIP, DIP = 0.12, -0.05      # bumps: about 120 per 1 000 steps, dip -0.05
P_BURST, BURST = 0.001, 0.2   # meals: about 0.5-1 per 1 000 steps


@dataclass(frozen=True)
class Size:
    n_sens: int
    pools: int
    n_motor: int     # per pool
    n_inh: int       # per pool

    @property
    def nm(self): return self.pools * self.n_motor
    @property
    def ni(self): return self.pools * self.n_inh
    @property
    def neurons(self): return self.n_sens + self.nm + self.ni
    @property
    def plastic(self): return self.n_sens * self.nm


SIZES = {
    "bridge": Size(80, 2, 20, 5),        # 130 neurons, 3 200 plastic synapses
    "quarter": Size(162, 5, 5, 1),       # 192 neurons, 4 050
    "maze": Size(648, 5, 20, 5),         # 773 neurons, 64 800 (the maze brain)
    "x4": Size(2592, 5, 80, 20),         # 3 092 neurons, 1 036 800
}


def cfg():
    from abi.agent_ba import D3
    return D3


def draw_inputs(rng, size: Size, gain: np.ndarray):
    """One world step of synthetic input for one organism (numpy; shared by ref and the equality check)."""
    c = cfg()
    pool = np.repeat(np.arange(size.pools), size.n_motor)
    sens = gain * (rng.random(size.n_sens) < ACTIVE)
    mot = c.motor_bias + c.motor_sigma * rng.standard_normal(size.nm) \
        + c.motor_sigma_pool * rng.standard_normal(size.pools)[pool]
    r = rng.random()
    da = DIP if r < P_DIP else (BURST if r < P_DIP + P_BURST else 0.0)
    return sens, mot, da, rng.random()


# ------------------------------------------------------------------ ref: the current code, unchanged
class RefBrain:
    """abi.net.Network wired as ABIAgent.__init__ does, stepped as BAAgent.act does (B, then A, k = 1)."""

    def __init__(self, size: Size, seed: int):
        from abi.net import MODE_DA, Network, Plasticity
        c, s = cfg(), size
        self.size, ns, nm = s, s.n_sens, s.nm
        self.pool = np.repeat(np.arange(s.pools), s.n_motor)
        self.net = net = Network(["RS"] * (ns + nm) + ["FS"] * s.ni, seed=seed, plasticity=Plasticity(
            mode=MODE_DA, a_plus=c.a_plus, a_minus=c.a_minus, tau_c=c.tau_c, tau_d=c.tau_d,
            da_tonic=c.da_tonic, w_max=c.w_max))
        rng = np.random.default_rng(seed)
        self.w0 = rng.uniform(0.0, c.w_init, ns * nm)
        self.gain = rng.uniform(0.8, 1.2, ns) * c.sens_I
        pre, post, w = [np.repeat(np.arange(ns), nm)], [np.tile(ns + np.arange(nm), ns)], [self.w0]
        for p in range(s.pools):
            mot = ns + np.flatnonzero(self.pool == p)
            others = ns + np.flatnonzero(self.pool != p)
            inh = ns + nm + p * s.n_inh + np.arange(s.n_inh)
            pre += [np.repeat(mot, len(inh)), np.repeat(inh, len(others))]
            post += [np.tile(inh, len(mot)), np.tile(others, len(inh))]
            w += [np.full(len(mot) * len(inh), c.w_mi), np.full(len(inh) * len(others), -c.w_inh)]
        net.set_synapses(np.concatenate(pre), np.concatenate(post), np.concatenate(w))
        net.plastic = np.ascontiguousarray(net.syn_pre < ns)
        self._k = np.flatnonzero(net.plastic)
        self._post = net.syn_post[self._k] - ns
        self._post_pool = self.pool[self._post]
        self._target = np.bincount(self._post, weights=net.w[self._k], minlength=nm)

    def step(self, sens, mot, da, tie) -> int:
        c, net, s = cfg(), self.net, self.size
        ns, nm = s.n_sens, s.nm
        net.I_ext[:ns] = sens
        net.I_ext[ns:ns + nm] = mot
        pulse = np.zeros(STEP_MS)
        pulse[0] = da
        _, ids = net.run(STEP_MS, da_pulse=pulse, record_cap=4000 * max(1, s.neurons // 773))
        m = ids[(ids >= ns) & (ids < ns + nm)] - ns
        counts = np.bincount(self.pool[m], minlength=s.pools)
        best = np.flatnonzero(counts == counts.max())
        a = int(best[int(tie * len(best))])
        net.elig[self._k[self._post_pool != a]] = 0.0                                   # B
        sm = np.bincount(self._post, weights=net.w[self._k], minlength=nm)
        net.w[self._k] = np.clip(net.w[self._k] + ((self._target - sm) / ns)[self._post], 0.0, c.w_max)   # A
        self.counts = counts
        return a

    def weights(self) -> np.ndarray:
        """[nm, ns], as the batched program stores them."""
        s = self.size
        return self.net.w[self._k].reshape(s.n_sens, s.nm).T.copy()


# ------------------------------------------------------------------ torch: P organisms in one program
class Batched:
    def __init__(self, size: Size, P: int, device: str, dtype: str, seed: int = 0, w0=None, gain=None,
                 profile: bool = False):
        import torch
        self.torch, self.size, self.P = torch, size, P
        self.dev = torch.device(device)
        self.dt = torch.float64 if dtype == "f64" else torch.float32
        c, s, kw = cfg(), size, dict(device=self.dev, dtype=torch.float64 if dtype == "f64" else torch.float32)
        self.kw = kw
        ns, nm, ni, N = s.n_sens, s.nm, s.ni, s.neurons
        self.g = torch.Generator(device=self.dev).manual_seed(seed)
        rs, fs = (0.02, 0.2, -65.0, 8.0), (0.1, 0.2, -65.0, 2.0)
        prm = torch.tensor([rs] * (ns + nm) + [fs] * ni, **kw)
        self.a01, self.b, self.c, self.d = 0.1 * prm[:, 0], prm[:, 1], prm[:, 2], prm[:, 3]
        self.v = torch.full((P, N), -65.0, **kw)
        self.u = self.b * self.v
        self.I_ext = torch.zeros(P, N, **kw)
        self.I_next = torch.zeros(P, N, **kw)
        self.x_pre = torch.zeros(P, ns, **kw)
        self.y_post = torch.zeros(P, nm, **kw)
        self.D = torch.zeros(P, **kw)
        self.W = (torch.rand(P, nm, ns, generator=self.g, **kw) * c.w_init) if w0 is None \
            else torch.as_tensor(w0, **kw).reshape(P, nm, ns).clone()
        self.gain = (0.8 + 0.4 * torch.rand(P, ns, generator=self.g, **kw)) * c.sens_I if gain is None \
            else torch.as_tensor(gain, **kw).reshape(P, ns)
        self.elig = torch.zeros(P, nm, ns, **kw)
        self.target = self.W.sum(2)
        self.Sm = torch.zeros(P, nm, 10, **kw)
        self.Xp = torch.zeros(P, 10, ns, **kw)
        self.Ss = torch.zeros(P, 10, ns, **kw)
        self.Yp = torch.zeros(P, nm, 10, **kw)
        self.pool = torch.arange(s.pools, device=self.dev).repeat_interleave(s.n_motor)
        self.dec_plus, self.dec_minus = math.exp(-1 / 20.0), math.exp(-1 / 20.0)
        self.dec_d, self.decay10 = math.exp(-1 / c.tau_d), math.exp(-1 / c.tau_c) ** 10
        self.profile = profile
        self.phase = {k: 0.0 for k in ("inputs", "neurons", "currents", "plasticity", "B+A")}

    def sync(self):
        if self.dev.type == "cuda":
            self.torch.cuda.synchronize()

    def _tick(self, name, t0):
        if self.profile:
            self.sync()
            t1 = time.perf_counter()
            self.phase[name] += t1 - t0
            return t1
        return t0

    def random_inputs(self):
        torch, c, s, P = self.torch, cfg(), self.size, self.P
        t0 = time.perf_counter() if self.profile else 0.0
        ns, nm = s.n_sens, s.nm
        self.I_ext[:, :ns] = self.gain * (torch.rand(P, ns, generator=self.g, **self.kw) < ACTIVE)
        self.I_ext[:, ns:ns + nm] = c.motor_bias + c.motor_sigma * torch.randn(P, nm, generator=self.g, **self.kw) \
            + c.motor_sigma_pool * torch.randn(P, s.pools, generator=self.g, **self.kw)[:, self.pool]
        r = torch.rand(P, generator=self.g, **self.kw)
        da = torch.where(r < P_DIP, DIP, torch.where(r < P_DIP + P_BURST, BURST, 0.0)).to(self.dt)
        tie = torch.rand(P, generator=self.g, **self.kw)
        self._tick("inputs", t0)
        return da, tie

    def set_inputs(self, sens, mot):
        s = self.size
        self.I_ext[:, :s.n_sens] = self.torch.as_tensor(sens, **self.kw).reshape(self.P, -1)
        self.I_ext[:, s.n_sens:s.n_sens + s.nm] = self.torch.as_tensor(mot, **self.kw).reshape(self.P, -1)

    def step(self, da, tie):
        """One world step (20 ms) for all organisms; returns the chosen action of each."""
        torch, c, s, P = self.torch, cfg(), self.size, self.P
        ns, nm, ni = s.n_sens, s.nm, s.ni
        counts = torch.zeros(P, s.pools, **self.kw)
        t0 = time.perf_counter() if self.profile else 0.0
        for t in range(STEP_MS):
            I = self.I_next + self.I_ext
            v, u = self.v, self.u
            spiked = torch.zeros_like(v, dtype=torch.bool)
            for _ in range(10):
                v = v + 0.1 * (0.04 * v * v + 5.0 * v + 140.0 - u + I)
                u = u + self.a01 * (self.b * v - u)
                m = v >= 30.0
                spiked |= m
                v = torch.where(m, self.c, v)
                u = torch.where(m, u + self.d, u)
            self.v, self.u = v, u
            sp = spiked.to(self.dt)
            s_s, s_m, s_i = sp[:, :ns], sp[:, ns:ns + nm], sp[:, ns + nm:]
            t0 = self._tick("neurons", t0)
            pm = s_m.view(P, s.pools, s.n_motor).sum(2)                       # motor spikes per pool
            pi = s_i.view(P, s.pools, s.n_inh).sum(2)                         # interneuron spikes per pool
            self.I_next[:, :ns] = 0.0
            self.I_next[:, ns:ns + nm] = torch.bmm(self.W, s_s.unsqueeze(2)).squeeze(2) \
                - c.w_inh * (pi.sum(1, keepdim=True) - pi)[:, self.pool]
            self.I_next[:, ns + nm:] = (c.w_mi * pm).repeat_interleave(s.n_inh, dim=1)
            counts += pm
            t0 = self._tick("currents", t0)
            k = t % 10
            self.Sm[:, :, k], self.Xp[:, k, :] = s_m, self.x_pre              # traces BEFORE this ms's spikes
            if c.a_minus != 0.0:
                self.Ss[:, k, :], self.Yp[:, :, k] = s_s, self.y_post
            self.x_pre = self.x_pre * self.dec_plus + s_s
            self.y_post = self.y_post * self.dec_minus + s_m
            self.D = self.D * self.dec_d + (da if t == 0 else 0.0)
            if k == 9:
                self.elig.baddbmm_(self.Sm, self.Xp, alpha=c.a_plus)
                if c.a_minus != 0.0:
                    self.elig.baddbmm_(self.Yp, self.Ss, alpha=-c.a_minus)
                self.W = (self.W + (c.da_tonic + self.D)[:, None, None] * self.elig).clamp_(0.0, c.w_max)
                self.elig *= self.decay10
            t0 = self._tick("plasticity", t0)
        mx = counts.max(1, keepdim=True).values
        best = counts == mx
        want = (tie * best.sum(1)).floor().long().unsqueeze(1)
        a = (best & ((best.cumsum(1) - 1) == want)).to(torch.int8).argmax(1)
        self.elig *= (self.pool[None, :] == a[:, None]).to(self.dt)[:, :, None]            # B
        self.W = (self.W + ((self.target - self.W.sum(2)) / ns)[:, :, None]).clamp_(0.0, c.w_max)   # A
        self._tick("B+A", t0)
        self.counts = counts
        return a


# ------------------------------------------------------------------ correctness (protocol A4)
def check(steps: int = 200, size_name: str = "maze", seed: int = 100) -> dict:
    """torch, float64, P = 1 against ref on identical inputs: same actions and motor spike counts every step."""
    size = SIZES[size_name]
    ref = RefBrain(size, seed)
    bat = Batched(size, 1, "cpu", "f64", w0=ref.weights(), gain=ref.gain / cfg().sens_I * cfg().sens_I)
    rng = np.random.default_rng(seed + 1)
    same_a = same_c = 0
    first = None
    for i in range(steps):
        sens, mot, da, tie = draw_inputs(rng, size, ref.gain)
        a_ref = ref.step(sens, mot, da, tie)
        bat.set_inputs(sens, mot)
        a_bat = int(bat.step(bat.torch.tensor([da], **bat.kw), bat.torch.tensor([tie], **bat.kw))[0])
        ok_c = bool(np.array_equal(ref.counts, bat.counts[0].numpy().astype(np.int64)))
        same_a += a_ref == a_bat
        same_c += ok_c
        if first is None and not (a_ref == a_bat and ok_c):
            first = i
    dw = float(np.abs(ref.weights() - bat.W[0].numpy()).max())
    return {"size": size_name, "steps": steps, "same_action": int(same_a), "same_counts": int(same_c),
            "first_difference": first, "max_weight_diff": dw, "motor_spikes_last_step": int(ref.counts.sum()),
            "passed": same_a == steps and same_c == steps and dw < 1e-9}


# ------------------------------------------------------------------ timing
def peak_rss_mb() -> float:
    class PMC(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
    try:
        pmc = PMC()
        pmc.cb = ctypes.sizeof(PMC)
        k32 = ctypes.WinDLL("kernel32")
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        psapi = ctypes.WinDLL("psapi")
        psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), ctypes.c_ulong]
        psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb)
        return pmc.PeakWorkingSetSize / 2**20
    except Exception:
        return float("nan")


def timed(step, sync, P: int, budget: float, max_steps: int, reps: int = 3) -> dict:
    t0, n = time.perf_counter(), 0
    while n < 3 or (time.perf_counter() - t0 < min(3.0, budget / 3) and n < 20):      # warm-up, not counted
        step()
        n += 1
    sync()
    rates, steps = [], []
    for _ in range(reps):
        t0, n = time.perf_counter(), 0
        while n < 3 or (time.perf_counter() - t0 < budget and n < max_steps):
            step()
            n += 1
        sync()
        rates.append(P * n / (time.perf_counter() - t0))
        steps.append(n)
    return {"ows_per_s": float(np.median(rates)), "ows_min": float(min(rates)), "ows_max": float(max(rates)),
            "steps_per_rep": steps}


def point(a) -> dict:
    size = SIZES[a.size]
    out = {"impl": a.impl, "device": a.device, "dtype": a.dtype, "size": a.size, "P": a.P,
           "neurons": size.neurons, "plastic_synapses": size.plastic}
    if a.impl == "ref":
        brains = [RefBrain(size, 100 + i) for i in range(a.P)]
        rng = np.random.default_rng(7)

        def step():
            for b in brains:
                b.step(*draw_inputs(rng, size, b.gain))
        out.update(timed(step, lambda: None, a.P, a.budget, a.max_steps))
        out["device"], out["dtype"] = "cpu", "f64"
        net = brains[0].net
        out["spikes_per_neuron_hz"] = net.energy()["rate_hz_per_neuron"]
        out["syn_events_per_ows"] = net.syn_events_total / (net.t / STEP_MS)
    else:
        import torch
        torch.set_num_threads(2)                                   # repository rule 6
        out["torch"], out["threads"] = torch.__version__, torch.get_num_threads()
        try:
            bat = Batched(size, a.P, a.device, a.dtype, profile=a.profile)

            def step():
                da, tie = bat.random_inputs()
                bat.step(da, tie)
            out.update(timed(step, bat.sync, a.P, a.budget, a.max_steps))
            out["motor_spikes_per_step"] = float(bat.counts.sum(1).mean())
            if a.profile:
                tot = sum(bat.phase.values())
                out["phase_share"] = {k: v / tot for k, v in bat.phase.items()}
            if a.device == "cuda":
                out["gpu_peak_mb"] = torch.cuda.max_memory_allocated() / 2**20
        except RuntimeError as e:
            if "out of memory" not in str(e).lower() and "allocate" not in str(e).lower():
                raise
            out["error"] = "out of memory"
    out["rss_peak_mb"] = peak_rss_mb()
    return out


# ------------------------------------------------------------------ A0: the real lives, code unchanged
def a0(steps: int, reps: int) -> dict:
    import cProfile
    import pstats
    from abi import bridge
    from benchmarks import rung1
    out = {"maze": [], "bridge": []}
    for _ in range(reps):
        t0 = time.perf_counter()
        rung1.life(("ba_intero", 100, steps, False, None))
        out["maze"].append(2 * steps / (time.perf_counter() - t0))      # agent steps; random-agent lives included
    for _ in range(reps):
        t0 = time.perf_counter()
        r = bridge.life((100, "external", "base"))
        out["bridge"].append({"wall_s": time.perf_counter() - t0,
                              "trials": sum(p["trials"] for p in r["phases"].values())})
    pr = cProfile.Profile()
    pr.enable()
    rung1.life(("ba_intero", 100, 500, False, None))
    pr.disable()
    st = pstats.Stats(pr)
    tot = st.total_tt
    share = {}
    for (fn, _line, name), (_cc, _nc, _tt, ct, _callers) in st.stats.items():
        f = fn.replace("\\", "/")
        if f.endswith("abi/net.py") and name == "run":
            share["brain (Network.run)"] = ct / tot
        elif f.endswith("abi/agent_ba.py") and name == "act":
            share["agent.act total (brain + B + A + input)"] = ct / tot
        elif f.endswith("world/env.py") and name == "step":
            share["world.step (agent's and random agent's worlds)"] = ct / tot
    out["profile_share"] = share
    out["maze_steps_per_window"] = steps
    return out


# ------------------------------------------------------------------ sweep
def grid(have_gpu: bool) -> list[dict]:
    g = []
    for size, P in [("quarter", 1), ("maze", 1), ("x4", 1), ("bridge", 1),
                    ("maze", 10), ("maze", 100), ("bridge", 10), ("bridge", 100)]:
        g.append(dict(impl="ref", device="cpu", dtype="f64", size=size, P=P))
    for dev in (["cpu", "cuda"] if have_gpu else ["cpu"]):
        big = dev == "cuda"
        pts = [("maze", p) for p in (1, 10, 100, 1000)] + [("bridge", p) for p in (1, 10, 100, 1000, 10000)] \
            + [("quarter", 100), ("quarter", 1000), ("x4", 1), ("x4", 10), ("x4", 100)]
        if big:
            pts += [("maze", 3000), ("maze", 10000), ("bridge", 100000)]
        g += [dict(impl="torch", device=dev, dtype="f32", size=s, P=p) for s, p in pts]
    for dev in (["cpu", "cuda"] if have_gpu else ["cpu"]):
        g += [dict(impl="torch", device=dev, dtype="f32", size="maze", P=p, profile=True) for p in (1, 1000)]
    return g


def sweep(a) -> None:
    from common.runlog import new_run, write_json
    run = new_run("abi_speed", vars(a), a.tag)
    res = []
    for g in grid(bool(a.gpu_python)):
        py = a.gpu_python if g["impl"] == "torch" and a.gpu_python else sys.executable
        cmd = [py, "-m", "benchmarks.speed", "point", "--impl", g["impl"], "--device", g["device"],
               "--dtype", g["dtype"], "--size", g["size"], "--P", str(g["P"]), "--budget", str(a.budget)]
        if g.get("profile"):
            cmd.append("--profile")
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=a.timeout)
            line = [x for x in p.stdout.splitlines() if x.startswith("{")]
            r = json.loads(line[-1]) if line else {**g, "error": (p.stderr or "no output")[-300:]}
        except subprocess.TimeoutExpired:
            r = {**g, "error": "timeout"}
        r["profile"] = bool(g.get("profile"))
        res.append(r)
        print(json.dumps(r), flush=True)
        write_json(run / "points.json", res)
    print(run)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    p0 = sub.add_parser("a0")
    p0.add_argument("--steps", type=int, default=5000)
    p0.add_argument("--reps", type=int, default=3)
    pp = sub.add_parser("point")
    pp.add_argument("--impl", choices=("ref", "torch"), required=True)
    pp.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    pp.add_argument("--dtype", choices=("f32", "f64"), default="f32")
    pp.add_argument("--size", choices=tuple(SIZES), default="maze")
    pp.add_argument("--P", type=int, default=1)
    pp.add_argument("--budget", type=float, default=8.0)
    pp.add_argument("--max-steps", type=int, default=2000)
    pp.add_argument("--profile", action="store_true")
    ps = sub.add_parser("sweep")
    ps.add_argument("--gpu-python", default="")
    ps.add_argument("--budget", type=float, default=8.0)
    ps.add_argument("--timeout", type=float, default=600.0)
    ps.add_argument("--tag", default="")
    a = ap.parse_args()
    if a.cmd == "check":
        print(json.dumps([check(200, "maze"), check(200, "bridge")]))
    elif a.cmd == "a0":
        print(json.dumps(a0(a.steps, a.reps)))
    elif a.cmd == "point":
        print(json.dumps(point(a)))
    else:
        sweep(a)


if __name__ == "__main__":
    main()
