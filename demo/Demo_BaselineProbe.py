"""Demo_BaselineProbe - the probe that calibrated R_min and C_backhaul.

Unconstrained Problem 1 starves most users by construction; this measures it,
and the measurement is where R_min = 3 Mbps and C_backhaul = 50 Mbps/AP come
from. Mirror of matlab/demo/Demo_BaselineProbe.m
"""

import os

import numpy as np

from ..alg import run_ga
from ..functions import make_objective, per_ap_load, per_user_rates
from .common import K, M, PMAX, result_path, S, build_channel


def run(n_trials=3, generations=300, pop_size=20, seed0=900):
    print("=== Baseline probe on Problem 1 (unconstrained sum-rate) ===")
    rates, loads = [], []
    for t in range(n_trials):
        rm = build_channel(seed0 + t)
        f = make_objective("sumrate", rm, PMAX)
        g, b, _ = run_ga(f, S, M, K, generations, pop_size,
                         rng=np.random.default_rng(seed0 + 50 + t))
        r = per_user_rates(g, rm, PMAX)
        l = per_ap_load(g, rm, PMAX)
        rates.append(r)
        loads.append(l)
        print(f"  trial {t+1}: sum={b:8.3f}  per-user median={np.median(r):6.2f} "
              f"mean={r.mean():6.2f}   per-AP median={np.median(l):6.2f} "
              f"mean={l.mean():7.2f} max={l.max():7.2f}")

    r = np.concatenate(rates)
    l = np.concatenate(loads)
    print(f"\n  pooled per-user rate : median {np.median(r):.2f}  mean {r.mean():.2f} Mbps")
    print(f"  pooled per-AP load   : median {np.median(l):.2f}  mean {l.mean():.2f}  "
          f"p90 {np.percentile(l,90):.2f}  max {l.max():.2f} Mbps")
    np.savez(result_path("baseline_probe.npz"), rates=r, loads=l)


if __name__ == "__main__":
    run()
