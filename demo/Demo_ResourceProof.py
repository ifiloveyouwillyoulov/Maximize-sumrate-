"""Demo_ResourceProof - guard k=5 vs tuned GA / HGA vs fresh MetaDE, sum-rate,
measured the way the reference papers ask for.

Per channel 100..119 every arm is re-run with every objective call recorded
(value and CPU time):

    quality     regret to f*  (f* = best value any arm reached on the channel);
                success at precision eps in {1e-2, 1e-3, 1e-4}       [COCO]
    speed       runtime = objective calls until best-so-far >= (1-eps) f*;
                unsuccessful runs count as failures (inf)            [COCO]
                paired Wilcoxon on runtime, failures ranked last     [Bartz-B.]
    resources   calls ("flour") and CPU seconds ("electricity") per channel,
                plus one-off setup: guard library (5 fresh runs on 3000..3004),
                GA/HGA tuning (210 runs on 3000..3004)               [Bartz-B. 7.5]

Arms (seeds identical to the earlier demos, results asserted equal):
    GA (tuned), HGA (tuned)   Demo_Convergence_Rate_Tuned configuration
    Guard k=5                 race 5 library theta for PROBE gen, keep leader
    MetaDE (fresh)            Alg_MetaDE_Paper from scratch

    python3 -m metade.demo.Demo_ResourceProof            (~9 min)

Writes resource_proof_sumrate.{json,npz}, fig_resource_proof.png.
"""

import json
import os
import time

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon

from ..alg import run_ga, run_hga
from ..alg.Alg_MetaDE_Paper import run_metade_paper
from ..alg.Alg_PDE import run_pde
from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, build_channel, save_panels
from .Demo_FullPipeline import GENS, PAPER_CFG, POP, PROBE
from .Demo_SlideFigures import GREY, LGREY, NAVY, RED, _frame

ARMS = ("GA (tuned)", "HGA (tuned)", "Guard k=5", "MetaDE (fresh)")
EPS = (1e-2, 1e-3, 1e-4)


class Rec:
    """Objective wrapper: every value, CPU time inside the objective."""

    def __init__(self, f):
        self.f, self.v, self.t_obj = f, [], 0.0

    def __call__(self, x):
        t0 = time.process_time()
        y = self.f(x)
        self.t_obj += time.process_time() - t0
        self.v.append(y)
        return y


def timed(fn, f):
    r = Rec(f)
    t0 = time.process_time()
    out = fn(r)
    return out, np.asarray(r.v), time.process_time() - t0


def _pde(f, theta, seed, gens):
    dim = K * (S + M + 1)
    init = np.random.default_rng(seed).random((POP, dim))
    return run_pde(f, dim, gens, POP, theta, rng=np.random.default_rng(seed + 1),
                   init_pop=init, jitter=0.0)


def guard(f, lib, seed):
    race = [timed(lambda g, th=th: _pde(g, th, seed + 7000, PROBE), f) for th in lib]
    lead = int(np.argmax([r[0][1] for r in race]))
    full = timed(lambda g: _pde(g, lib[lead], seed + 7000, GENS), f)
    n = POP * (PROBE + 1)
    assert np.allclose(full[1][:n], race[lead][1])
    seq = [r[1][g:g + POP] for g in range(0, n, POP) for r in race]
    seq.append(full[1][n:])
    cpu = sum(r[2] for r in race) + full[2] - race[lead][2]
    return full[0][1], np.concatenate(seq), cpu


def runtime(values, target):
    hit = np.flatnonzero(np.maximum.accumulate(values) >= target)
    return float(hit[0] + 1) if hit.size else np.inf


def run(n=20, seed0=100):
    tuned = np.load(result_path("convergence_sumrate_tuned.npz"))
    chosen = json.loads(str(tuned["chosen"]))
    lib = np.load(result_path("equal_channels_sumrate.npz"))["library"]
    final = {a: np.zeros(n) for a in ARMS}
    calls = {a: np.zeros(n) for a in ARMS}
    cpu = {a: np.zeros(n) for a in ARMS}
    values = {a: [] for a in ARMS}
    t0 = time.time()

    for r in range(n):
        seed = seed0 + r
        f = make_objective("sumrate", build_channel(seed), PMAX)
        rng = np.random.default_rng(seed0 + 1000 + r)
        out = {
            "GA (tuned)": timed(lambda g: run_ga(g, S, M, K, 300, 20, rng=rng,
                                                 **chosen["GA"])[1], f),
            "HGA (tuned)": timed(lambda g: run_hga(g, S, M, K, 300, 20, rng=rng,
                                                   **chosen["HGA"])[1], f),
        }
        gb, gv, gc = guard(f, lib, seed)
        out["Guard k=5"] = (gb, gv, gc)
        out["MetaDE (fresh)"] = timed(lambda g: run_metade_paper(
            g, S, M, K, rng=np.random.default_rng(seed + 50), **PAPER_CFG)[1], f)
        for a in ARMS:
            final[a][r], v, cpu[a][r] = out[a]
            calls[a][r] = v.size
            values[a].append(v)
        assert np.isclose(final["GA (tuned)"][r], tuned["best_GA"][r])
        assert np.isclose(final["HGA (tuned)"][r], tuned["best_HGA"][r])
        assert np.isclose(final["MetaDE (fresh)"][r], tuned["best_MetaDE"][r])
        print(f"  channel {seed}: " + "  ".join(
            f"{a}={final[a][r]:.3f}/{cpu[a][r]:.2f}s" for a in ARMS)
            + f"  [{time.time() - t0:.0f}s]", flush=True)

    fstar = np.max([final[a] for a in ARMS], axis=0)
    rt = {a: np.array([[runtime(values[a][r], (1 - e) * fstar[r]) for e in EPS]
                       for r in range(n)]) for a in ARMS}
    regret = {a: 100 * (fstar - final[a]) / fstar for a in ARMS}

    # one-off setup cost, measured on the same machine
    setup_cpu = {"Guard k=5": 5 * cpu["MetaDE (fresh)"].mean(),
                 "GA (tuned)": 21 * 5 * cpu["GA (tuned)"].mean(),
                 "HGA (tuned)": 21 * 5 * cpu["HGA (tuned)"].mean(),
                 "MetaDE (fresh)": 0.0}
    setup_calls = {"Guard k=5": 5 * 365_040, "GA (tuned)": 21 * 5 * 6_020,
                   "HGA (tuned)": 21 * 5 * 6_020, "MetaDE (fresh)": 0}

    def wil(a, b, j):
        x, y = rt[a][:, j], rt[b][:, j]
        big = 1e9
        x, y = np.where(np.isinf(x), big, x), np.where(np.isinf(y), big, y)
        nz = x != y
        return float(wilcoxon(x[nz], y[nz]).pvalue) if nz.sum() else 1.0

    out = {"n_channels": n, "eps": EPS, "arms": {}}
    for a in ARMS:
        out["arms"][a] = {
            "mean_final": float(final[a].mean()),
            "regret_mean_pct": float(regret[a].mean()),
            "regret_max_pct": float(regret[a].max()),
            "success": {str(e): int(np.isfinite(rt[a][:, j]).sum())
                        for j, e in enumerate(EPS)},
            "median_runtime_calls": {str(e): float(np.median(rt[a][:, j]))
                                     for j, e in enumerate(EPS)},
            "calls_per_channel": float(calls[a].mean()),
            "cpu_per_channel_s": float(cpu[a].mean()),
            "setup_calls": setup_calls[a], "setup_cpu_s": float(setup_cpu[a])}
    out["wilcoxon_runtime_guard_vs"] = {
        b: {str(e): wil("Guard k=5", b, j) for j, e in enumerate(EPS)}
        for b in ARMS if b != "Guard k=5"}
    with open(result_path("resource_proof_sumrate.json"), "w") as h:
        json.dump(out, h, indent=2, default=float)
    np.savez(result_path("resource_proof_sumrate.npz"), fstar=fstar,
             **{f"final_{a}": final[a] for a in ARMS},
             **{f"rt_{a}": rt[a] for a in ARMS},
             **{f"cpu_{a}": cpu[a] for a in ARMS},
             **{f"calls_{a}": calls[a] for a in ARMS})
    for a in ARMS:
        d = out["arms"][a]
        print(f"  {a:15s} final {d['mean_final']:.2f}  regret mean {d['regret_mean_pct']:.4f}% "
              f"max {d['regret_max_pct']:.4f}%  success {d['success']}  "
              f"median rt {d['median_runtime_calls']}  calls {d['calls_per_channel']:,.0f}  "
              f"cpu {d['cpu_per_channel_s']:.2f}s  setup {d['setup_calls']:,} calls / "
              f"{d['setup_cpu_s']:.0f}s")
    print("  Wilcoxon runtime, guard vs:", out["wilcoxon_runtime_guard_vs"])
    plot(rt, out)
    return out


COL = {"GA (tuned)": (GREY, "--"), "HGA (tuned)": (LGREY, "-"),
       "Guard k=5": (RED, "-"), "MetaDE (fresh)": (NAVY, "-")}


def plot(rt, out):
    f, (a1, a2) = plt.subplots(1, 2, figsize=(13.2, 4.6))

    # left: runtime ECDF over (channel, target) pairs - COCO style
    for a in ARMS:
        x = np.sort(rt[a].ravel())
        n = x.size
        xs = np.r_[x[np.isfinite(x)], 4e5]
        ys = np.r_[np.arange(1, np.isfinite(x).sum() + 1) / n, np.isfinite(x).mean()]
        c, ls = COL[a]
        a1.step(xs, ys, where="post", color=c, ls=ls, lw=2.6 if "Guard" in a else 2.0,
                label=a)
    a1.set_xscale("log")
    a1.set_xlim(20, 4e5)
    a1.set_ylim(0, 1.02)
    a1.set_xlabel("Objective calls")
    a1.set_ylabel("Fraction of (channel, target) solved")
    a1.legend(loc="upper left", frameon=True, framealpha=1.0,
              edgecolor="#C5CCD4", fontsize=12)
    _frame(a1)

    # right: cumulative CPU over R channels, setup paid once
    R = np.arange(1, 21)
    for a in ARMS:
        d = out["arms"][a]
        y = d["setup_cpu_s"] + d["cpu_per_channel_s"] * R
        c, ls = COL[a]
        a2.plot(R, y, ls, color=c, lw=2.6 if "Guard" in a else 2.0, label=a)
        va = {"GA (tuned)": "bottom", "HGA (tuned)": "top"}.get(a, "center")
        a2.text(R[-1] + 0.35, y[-1], f"{y[-1]:.0f} s", color=c, fontsize=12,
                va=va)
    a2.set_xlim(0.5, R[-1] + 3)
    a2.set_xticks([1, 5, 10, 15, 20])
    a2.set_xlabel("Channels solved")
    a2.set_ylabel("Cumulative CPU time (s)")
    _frame(a2)

    f.tight_layout(pad=1.5)
    path = result_path("fig_resource_proof.png")
    f.savefig(path, dpi=260, facecolor="white", transparent=False)
    save_panels(f, path)
    plt.close(f)
    print("wrote", path)


def replot():
    d = np.load(result_path("resource_proof_sumrate.npz"))
    out = json.load(open(result_path("resource_proof_sumrate.json")))
    plot({a: d[f"rt_{a}"] for a in ARMS}, out)


if __name__ == "__main__":
    run()
