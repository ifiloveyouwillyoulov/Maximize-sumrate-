"""Demo_MonteCarloClosedForm_Letter - validate the closed-form rate.

Mandatory: the rate function was rebuilt, so nothing downstream may be trusted
until this passes. Mirror of matlab/demo/Demo_MonteCarloClosedForm_Letter.m
"""

import os
import time

import numpy as np
import matplotlib.pyplot as plt

from ..functions import monte_carlo_rate
from .common import K, M, PMAX, result_path, S, build_channel


def run(n_small=3000, seeds=(3, 21, 42)):
    print("=== Closed form vs Monte Carlo ===")
    rows = []
    for sd in seeds:
        rm = build_channel(sd)
        A = np.ones((K, S + M))
        p = np.full(K, PMAX)
        cf = rm.rates(A, p)
        t0 = time.time()
        mc = monte_carlo_rate(A, p, rm.ch, n_small=n_small,
                              rng=np.random.default_rng(sd + 777))
        err = 100 * abs(cf.sum() - mc.sum()) / mc.sum()
        print(f"  seed {sd:3d}:  CF sum = {cf.sum():9.4f}   MC sum = {mc.sum():9.4f}"
              f"   err = {err:5.2f} %   ({time.time()-t0:.1f}s)")
        rows.append((sd, cf, mc))

    np.savez(result_path("montecarlo_validation.npz"),
             seeds=np.array([r[0] for r in rows]),
             cf=np.array([r[1] for r in rows]),
             mc=np.array([r[2] for r in rows]))

    allcf = np.concatenate([r[1] for r in rows])
    allmc = np.concatenate([r[2] for r in rows])
    lim = max(allcf.max(), allmc.max()) * 1.05
    plt.figure(figsize=(5.8, 5.4))
    plt.plot([0, lim], [0, lim], color="0.5", lw=1, ls="--", label="ideal")
    plt.scatter(allmc, allcf, s=34, color="red", zorder=3, label="per user")
    plt.xlabel("Monte-Carlo rate (Mbps)", fontsize=12)
    plt.ylabel("Closed-form rate (Mbps)", fontsize=12)
    plt.title("Closed form vs Monte Carlo", fontsize=13, fontweight="bold")
    plt.grid(True, alpha=0.35)
    plt.legend()
    plt.tight_layout()
    plt.savefig(result_path("montecarlo_validation.png"), dpi=160)
    plt.close()
    print("  saved results/montecarlo_validation.{npz,png}")


if __name__ == "__main__":
    run()
