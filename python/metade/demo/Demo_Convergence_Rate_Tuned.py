"""Demo_Convergence_Rate_Tuned - sum-rate convergence: lightly tuned GA / HGA
against fresh paper MetaDE.

Tuning (Bartz-Beielstein et al. 2020, Sec. 7.5: no tuned-vs-untuned comparison)
    space    pc in {0.5..0.9} with pm = 1 - pc   (keeps 20 calls / generation)
             mu in [0.005, 0.1] (log), eta_c in [2, 30], eta_m in [5, 50]
    design   Latin hypercube, N_CFG points + the default configuration
    data     source channels 3000..3004 (the MetaDE library's), 1 run each,
             300 generations x pop 20 = 6,020 calls
    choice   lowest mean rank over the source channels (blocked, as in F-Race)

Evaluation on channels 100..119 (as Demo_Convergence_Rate):
    GA, HGA  tuned configuration, 300 generations
    MetaDE   Alg_MetaDE_Paper from scratch on every channel; its curve is the
             300-generation power-up executor that produced the final answer

    python3 -m metade.demo.Demo_Convergence_Rate_Tuned       (~8 min)

Writes ga_tuning_sumrate.json, convergence_sumrate_tuned.{npz,png}.
"""

import json
import os
import time

import numpy as np

from ..alg import run_ga, run_hga
from ..alg import Alg_MetaDE_Paper as amp
from ..functions import make_objective
from .common import (K, M, PMAX, result_path, S, STYLE, build_channel,
                     plot_convergence, report_convergence)
from .Demo_FullPipeline import PAPER_CFG

N_CFG = 20
SOURCES = range(3000, 3005)
DEFAULT = dict(pc=0.8, pm=0.2, mu=0.02, eta_c=15.0, eta_m=20.0)
NAMES = ("GA (tuned)", "HGA (tuned)", "MetaDE")
STYLE.setdefault("GA (tuned)", STYLE["GA"])
STYLE.setdefault("HGA (tuned)", STYLE["HGA"])


def lhd_configs(n, rng):
    u = (np.argsort(rng.random((4, n)), axis=1).T + rng.random((n, 4))) / n
    cfgs = [dict(DEFAULT)]
    for a, b, c, d in u:
        pc = 0.5 + 0.1 * min(int(a * 5), 4)
        cfgs.append(dict(pc=round(pc, 1), pm=round(1 - pc, 1),
                         mu=float(np.exp(np.log(0.005) + b * np.log(20))),
                         eta_c=2 + 28 * c, eta_m=5 + 45 * d))
    return cfgs


def tune(alg, cfgs):
    score = np.zeros((len(SOURCES), len(cfgs)))
    for s, seed in enumerate(SOURCES):
        f = make_objective("sumrate", build_channel(seed), PMAX)
        for c, cfg in enumerate(cfgs):
            score[s, c] = alg(f, S, M, K, 300, 20,
                              rng=np.random.default_rng(seed + 400 + c), **cfg)[1]
    rank = (-score).argsort(axis=1).argsort(axis=1).mean(axis=0)
    return int(np.argmin(rank)), rank, score


def fresh_metade_curve(f, seed):
    """Run paper MetaDE; return (final value, curve of the executor that
    produced it)."""
    runs, orig = [], amp.run_pde

    def rec(*a, **k):
        out = orig(*a, **k)
        runs.append(out)
        return out

    amp.run_pde = rec
    try:
        _, fit, _ = amp.run_metade_paper(f, S, M, K,
                                         rng=np.random.default_rng(seed + 50),
                                         **PAPER_CFG)
    finally:
        amp.run_pde = orig
    best = max(runs, key=lambda r: r[1])
    assert np.isclose(best[1], fit)
    return fit, np.maximum.accumulate(best[2])


def run(n_runs=20, seed0=100):
    t0 = time.time()
    cfgs = lhd_configs(N_CFG, np.random.default_rng(7))
    chosen = {}
    for name, alg in (("GA", run_ga), ("HGA", run_hga)):
        i, rank, score = tune(alg, cfgs)
        chosen[name] = cfgs[i]
        print(f"  {name}: chose config {i} {cfgs[i]}  mean rank {rank[i]:.1f} "
              f"(default {rank[0]:.1f})  [{time.time() - t0:.0f}s]", flush=True)
    with open(result_path("ga_tuning_sumrate.json"), "w") as h:
        json.dump({"configs": cfgs, "chosen": chosen, "sources": list(SOURCES),
                   "calls": 2 * len(cfgs) * len(SOURCES) * 6020}, h, indent=2)

    conv = {n: np.zeros((n_runs, 300)) for n in NAMES}
    best = {n: np.zeros(n_runs) for n in NAMES}
    for r in range(n_runs):
        seed = seed0 + r
        f = make_objective("sumrate", build_channel(seed), PMAX)
        rng = np.random.default_rng(seed0 + 1000 + r)
        _, best["GA (tuned)"][r], conv["GA (tuned)"][r] = run_ga(
            f, S, M, K, 300, 20, rng=rng, **chosen["GA"])
        _, best["HGA (tuned)"][r], conv["HGA (tuned)"][r] = run_hga(
            f, S, M, K, 300, 20, rng=rng, **chosen["HGA"])
        best["MetaDE"][r], conv["MetaDE"][r] = fresh_metade_curve(f, seed)
        print(f"  run {r + 1:2d}/{n_runs}  " + "  ".join(
            f"{n}={best[n][r]:.3f}" for n in NAMES) + f"  [{time.time() - t0:.0f}s]",
            flush=True)

    np.savez(result_path("convergence_sumrate_tuned.npz"),
             conv_GA=conv["GA (tuned)"], conv_HGA=conv["HGA (tuned)"],
             conv_MetaDE=conv["MetaDE"], best_GA=best["GA (tuned)"],
             best_HGA=best["HGA (tuned)"], best_MetaDE=best["MetaDE"],
             chosen=json.dumps(chosen))
    mean = {n: conv[n].mean(axis=0) for n in NAMES}
    plot_convergence(mean, "Best Sum Rate (Mbps)",
                     "Convergence of Algorithms - Sum Rate",
                     "convergence_sumrate_tuned.png")
    report_convergence(mean)
    return mean


if __name__ == "__main__":
    run()


def plot_guard():
    """Guard k=5 (convergence_sumrate_guard5.npz) against the tuned GA / HGA
    of this demo - same channels 100..119, no new runs."""
    t = np.load(result_path("convergence_sumrate_tuned.npz"))
    g = np.load(result_path("convergence_sumrate_guard5.npz"))
    STYLE.setdefault("Guard k=5", STYLE["MetaDE"])
    mean = {"GA (tuned)": t["conv_GA"].mean(axis=0),
            "HGA (tuned)": t["conv_HGA"].mean(axis=0),
            "Guard k=5": g["conv_guard"].mean(axis=0)}
    plot_convergence(mean, "Best Sum Rate (Mbps)",
                     "Convergence of Algorithms - Sum Rate",
                     "convergence_sumrate_guard5_tuned.png")
    report_convergence(mean)
    return mean
