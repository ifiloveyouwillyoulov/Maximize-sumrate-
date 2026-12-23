"""Demo_Convergence_NewObjectives_Paired - THIS IS THE ONE THAT BLOCKS A CLAIM.

GA / HGA / MetaDE on Problems 3-5 over the SAME set of channel realizations,
with matched run counts.

The earlier unpaired scripts drew their own independent channels and used
different run counts (10 vs 3). BackhaulCap has the highest cross-realization
variance of all five objectives, so an unpaired, small-n comparison cannot
separate a real algorithmic advantage from a lucky draw. Until this has run,
DO NOT cite any GA / HGA / MetaDE ranking on Problems 3-5 in either direction.

Mirror of matlab/Demo_Convergence_NewObjectives_Paired.m
"""

import json
import os
import time

import numpy as np

from ..alg import run_ga, run_hga, run_metade_fresh
from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, build_channel


def run(objectives=("geomean", "qos", "backhaul"), n_realizations=5,
        generations=300, pop_size=20, profile="BALANCED_1TO2H_2026Q1",
        seed0=4200):
    print(f"=== Paired comparison, N={n_realizations} shared realizations ===")
    models = [build_channel(seed0 + r) for r in range(n_realizations)]
    out = {}
    for obj in objectives:
        print(f"\n--- {obj} ---")
        best = np.zeros((n_realizations, 3))
        t0 = time.time()
        for r in range(n_realizations):
            f = make_objective(obj, models[r], PMAX)
            rng = np.random.default_rng(seed0 + 900 + r)
            _, bGA, _ = run_ga(f, S, M, K, generations, pop_size, rng=rng)
            _, bHGA, _ = run_hga(f, S, M, K, generations, pop_size, rng=rng)
            _, bMDE, _, _ = run_metade_fresh(f, S, M, K, generations, pop_size,
                                             profile=profile, rng=rng)
            best[r] = [bGA, bHGA, bMDE]
            print(f"  realization {r+1}/{n_realizations}  GA={bGA:10.4f}  "
                  f"HGA={bHGA:10.4f}  MetaDE={bMDE:10.4f}  [{time.time()-t0:.0f}s]")
        d_ga = best[:, 2] - best[:, 0]
        d_hga = best[:, 2] - best[:, 1]
        print(f"  mean        GA={best[:,0].mean():10.4f}  "
              f"HGA={best[:,1].mean():10.4f}  MetaDE={best[:,2].mean():10.4f}")
        print(f"  paired diff MetaDE-GA : mean {d_ga.mean():+.4f}  (std {d_ga.std():.4f})")
        print(f"  paired diff MetaDE-HGA: mean {d_hga.mean():+.4f}  (std {d_hga.std():.4f})")
        out[obj] = best
    np.savez(result_path("newobjectives_paired.npz"),
             **{f"best_{o}": v for o, v in out.items()})
    return out


if __name__ == "__main__":
    run()
