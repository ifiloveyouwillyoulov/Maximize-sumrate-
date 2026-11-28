"""MetaDE with Transfer Learning.

    reuse_theta is None -> run the Evolver (expensive, 345,600 calls)
    otherwise           -> SKIP the Evolver entirely and use the stored theta*

The whole 15.1x saving is exactly that skip: the Evolver is 98 % of the cost of
a fresh run (345,600 of 351,600 objective calls).

Mirror of matlab/alg/Alg_MetaDE_WithTransfer.m"""

import numpy as np

from ..functions.gene_length import gene_length
from .Alg_MetaDE_Core import PROFILES, metade_evolver
from .Alg_PDE import run_pde


def run_metade(obj_func, num_sats, num_aps, num_ues, generations=300,
               pop_size=20, reuse_theta=None, profile="BALANCED_1TO2H_2026Q1",
               rng=None, verbose=False):
    """
    Port of Alg_MetaDE_WithTransfer.m.

        if reuse_theta is None:  run the Evolver (expensive)
        else:                    skip it entirely and use the stored theta*

    Returns (best_gene, best_fitness, convergence, theta_star).
    """
    rng = np.random.default_rng() if rng is None else rng
    dim = gene_length(num_sats, num_aps, num_ues)

    if reuse_theta is None:
        meta_iters, meta_pop, base_iters = PROFILES[profile]
        if verbose:
            print(f"[MetaDE] Stage 1 — Evolver, profile {profile} "
                  f"(meta_iters={meta_iters}, meta_pop={meta_pop}, base_iters={base_iters})")
        theta, _ = metade_evolver(obj_func, dim, meta_iters, meta_pop,
                                  base_iters, pop_size, rng=rng, verbose=verbose)
    else:
        if verbose:
            print("[MetaDE] Skipping Stage 1, reusing stored theta*")
        theta = np.asarray(reuse_theta, dtype=float)

    if verbose:
        names_b = {1: "rand", 2: "best", 3: "pbest", 4: "current"}
        names_c = {1: "bin", 2: "exp", 3: "arith"}
        print(f"[MetaDE] theta* = F={theta[0]:.4f} CR={theta[1]:.4f} "
              f"bl={names_b[int(round(theta[2]))]} br={names_b[int(round(theta[3]))]} "
              f"dn={int(round(theta[4]))} cs={names_c[int(round(theta[5]))]}")

    best, fbest, conv = run_pde(obj_func, dim, generations, pop_size, theta,
                                rng=rng, verbose=verbose)
    return best, fbest, conv, theta
