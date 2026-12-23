"""Demo_Convergence_Rate - Problem 1 (sum-rate), GA / HGA / MetaDE.

Transfer Learning ON: the Evolver runs once on the first realization and theta*
is reused for every later run. Mirror of matlab/demo/Demo_Convergence_Rate.m
"""

import json
import os
import time

import numpy as np

from ..alg import load_decision, run_ga, run_hga, run_metade
from ..alg.Alg_MetaDE_Core import PROFILES
from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, build_channel, plot_convergence, report_convergence


def run(n_runs=20, generations=300, pop_size=20,
        profile="BALANCED_1TO2H_2026Q1", seed0=100, transfer=True,
        landscape_summary=None, suffix=""):
    if transfer == "auto":
        summary_path = landscape_summary or result_path("landscape_summary.json")
        decision = load_decision(summary_path, "sumrate")
        transfer = bool(decision["allowed"])
        print(f"  landscape policy: transfer={'ON' if transfer else 'OFF'} "
              f"({decision['reason']})")
    print(f"=== Convergence - sum-rate  ({n_runs} runs x {generations} gen, "
          f"transfer {'ON' if transfer else 'OFF'}) ===")
    names = ("GA", "HGA", "MetaDE")
    conv = {n: np.zeros((n_runs, generations)) for n in names}
    best = {n: np.zeros(n_runs) for n in names}
    theta_star = None
    mi, mp, bi = PROFILES[profile]
    calls = {"stage1": 0, "stage2": 0}

    t0 = time.time()
    for r in range(n_runs):
        rm = build_channel(seed0 + r)
        f = make_objective("sumrate", rm, PMAX)
        rng = np.random.default_rng(seed0 + 1000 + r)

        _, b, c = run_ga(f, S, M, K, generations, pop_size, rng=rng)
        conv["GA"][r], best["GA"][r] = c, b
        _, b, c = run_hga(f, S, M, K, generations, pop_size, rng=rng)
        conv["HGA"][r], best["HGA"][r] = c, b

        reuse = theta_star if (transfer and theta_star is not None) else None
        if reuse is None:
            calls["stage1"] += mp * (mi + 1) * pop_size * (bi + 1)
        calls["stage2"] += pop_size * (generations + 1)
        _, b, c, th = run_metade(f, S, M, K, generations, pop_size,
                                 reuse_theta=reuse, profile=profile, rng=rng)
        conv["MetaDE"][r], best["MetaDE"][r] = c, b
        if transfer and theta_star is None:
            theta_star = th
        print(f"  run {r+1:2d}/{n_runs}  GA={best['GA'][r]:9.3f}  "
              f"HGA={best['HGA'][r]:9.3f}  MetaDE={best['MetaDE'][r]:9.3f}"
              f"   [{time.time()-t0:.0f}s]")

    mean = {n: conv[n].mean(axis=0) for n in names}
    np.savez(result_path(f"convergence_sumrate{suffix}.npz"),
             **{f"conv_{n}": conv[n] for n in names},
             **{f"best_{n}": best[n] for n in names},
             theta_star=np.array([] if theta_star is None else theta_star),
             calls=json.dumps(calls))
    plot_convergence(mean, "Best Sum Rate (Mbps)",
                     "Convergence of Algorithms - Sum Rate",
                     f"convergence_sumrate{suffix}.png")
    report_convergence(mean)
    print(f"  objective calls: stage1={calls['stage1']:,}  stage2={calls['stage2']:,}"
          f"  total={calls['stage1']+calls['stage2']:,}")
    return mean


if __name__ == "__main__":
    run()
