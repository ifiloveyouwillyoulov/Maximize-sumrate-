"""Demo_Convergence_EE - Problem 2 (energy efficiency), GA / HGA / MetaDE.

Transfer Learning OFF, deliberately: there is no production-budget measurement
showing reuse is free for EE, and OFF is the default.
Mirror of matlab/demo/Demo_Convergence_EE.m
"""

import os
import time

import numpy as np

from ..alg import run_ga, run_hga, run_metade
from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, build_channel, plot_convergence, report_convergence


def run(n_runs=20, generations=300, pop_size=20,
        profile="BALANCED_1TO2H_2026Q1", seed0=200):
    print(f"=== Convergence - energy efficiency  ({n_runs} runs x {generations} gen, "
          f"transfer OFF) ===")
    names = ("GA", "HGA", "MetaDE")
    conv = {n: np.zeros((n_runs, generations)) for n in names}
    best = {n: np.zeros(n_runs) for n in names}

    t0 = time.time()
    for r in range(n_runs):
        rm = build_channel(seed0 + r)
        f = make_objective("ee", rm, PMAX)
        rng = np.random.default_rng(seed0 + 1000 + r)

        _, b, c = run_ga(f, S, M, K, generations, pop_size, rng=rng)
        conv["GA"][r], best["GA"][r] = c, b
        _, b, c = run_hga(f, S, M, K, generations, pop_size, rng=rng)
        conv["HGA"][r], best["HGA"][r] = c, b
        _, b, c, _ = run_metade(f, S, M, K, generations, pop_size,
                                reuse_theta=None, profile=profile, rng=rng)
        conv["MetaDE"][r], best["MetaDE"][r] = c, b
        print(f"  run {r+1:2d}/{n_runs}  GA={best['GA'][r]:.4g}  "
              f"HGA={best['HGA'][r]:.4g}  MetaDE={best['MetaDE'][r]:.4g}"
              f"   [{time.time()-t0:.0f}s]")

    mean = {n: conv[n].mean(axis=0) for n in names}
    np.savez(result_path("convergence_ee.npz"),
             **{f"conv_{n}": conv[n] for n in names},
             **{f"best_{n}": best[n] for n in names})
    plot_convergence(mean, "Best Fitness (Energy Efficiency)",
                     "Convergence of Algorithms", "convergence_ee.png")
    report_convergence(mean)
    return mean


if __name__ == "__main__":
    run()
