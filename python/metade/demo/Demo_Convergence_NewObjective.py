"""Shared driver for Problems 3-5 convergence (GeoMean / QoS / BackhaulCap).

Transfer Learning is OFF for all three. Before ever switching it ON for one of
them, measure ground-truth cross-transfer loss with Demo_LandscapeStability
first - do not assume by analogy with Sum-Rate. That discipline is the point.

Mirror of matlab/Demo_Convergence_{GeoMean,QoS,BackhaulCap}.m
"""

import os
import time

import numpy as np

from ..alg import run_ga, run_hga, run_metade_fresh
from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, build_channel, plot_convergence, report_convergence

TITLES = {"geomean": "Geometric Mean", "qos": "QoS-constrained",
          "backhaul": "Backhaul-Capacity"}


def run(objective, n_runs=10, generations=300, pop_size=20,
        profile="BALANCED_1TO2H_2026Q1", seed0=300):
    label = TITLES.get(objective, objective)
    print(f"=== Convergence - {label}  ({n_runs} runs x {generations} gen, "
          f"transfer OFF) ===")
    names = ("GA", "HGA", "MetaDE")
    conv = {n: np.zeros((n_runs, generations)) for n in names}
    best = {n: np.zeros(n_runs) for n in names}

    t0 = time.time()
    for r in range(n_runs):
        rm = build_channel(seed0 + r)
        f = make_objective(objective, rm, PMAX)
        rng = np.random.default_rng(seed0 + 1000 + r)
        _, b, c = run_ga(f, S, M, K, generations, pop_size, rng=rng)
        conv["GA"][r], best["GA"][r] = c, b
        _, b, c = run_hga(f, S, M, K, generations, pop_size, rng=rng)
        conv["HGA"][r], best["HGA"][r] = c, b
        _, b, c, _ = run_metade_fresh(f, S, M, K, generations, pop_size,
                                      profile=profile, rng=rng)
        conv["MetaDE"][r], best["MetaDE"][r] = c, b
        print(f"  run {r+1:2d}/{n_runs}  GA={best['GA'][r]:10.4f}  "
              f"HGA={best['HGA'][r]:10.4f}  MetaDE={best['MetaDE'][r]:10.4f}"
              f"   [{time.time()-t0:.0f}s]")

    mean = {n: conv[n].mean(axis=0) for n in names}
    np.savez(result_path(f"convergence_{objective}.npz"),
             **{f"conv_{n}": conv[n] for n in names},
             **{f"best_{n}": best[n] for n in names})
    plot_convergence(mean, "Best Fitness",
                     f"Convergence of Algorithms - {label}",
                     f"convergence_{objective}.png")
    report_convergence(mean)
    return mean
