"""MetaDE as specified in arXiv:2502.10470v3 (Algorithm 3), kept separate from
the thesis variant (Alg_MetaDE_Core / Alg_MetaDE_WithTransfer), which is
unchanged.

Differences from the thesis variant, each taken from the paper:
    theta space   F, CR in [0, 1]; bl, br in {rand, best, pbest, current};
                  dn in {1, 2, 3, 4}; cs in {bin, exp, arith}  (Sec. III-A)
    decoding      floor(u), so every category gets an equal share (Alg. 3 l.6)
    one-shot      every executor starts from the same seed      (Sec. III-C)
    power-up      final Evolver iteration runs executors for 5 G' (Sec. III-D)
    output        the best solution found by ANY executor - there is no
                  separate Stage 2 that restarts from scratch     (Alg. 3 l.15)
    executor      plain PDE, no jitter
"""

import numpy as np

from ..functions.gene_length import gene_length
from .Alg_PDE import run_pde

EPS = 1e-9
# u -> theta: F, CR continuous; bl, br, dn, cs decoded with floor
PAPER_LB = np.array([0.0, 0.0, 1.0, 1.0, 1.0, 1.0])
PAPER_UB = np.array([1.0, 1.0, 5.0 - EPS, 5.0 - EPS, 5.0 - EPS, 4.0 - EPS])


def decode(u):
    return np.array([u[0], u[1], *np.floor(u[2:])])


def paper_budget(meta_iters, meta_pop, base_iters, base_pop, power_up=5):
    """Objective calls of one run: initial meta population, meta_iters - 1
    ordinary iterations, and a final power-up iteration."""
    ordinary = meta_pop * base_pop * (base_iters + 1)
    final = meta_pop * base_pop * (power_up * base_iters + 1)
    return meta_pop * base_pop * (base_iters + 1) + (meta_iters - 1) * ordinary + final


def run_metade_paper(obj_func, num_sats, num_aps, num_ues, meta_iters=20,
                     meta_pop=12, base_iters=60, base_pop=20, power_up=5,
                     F_meta=0.5, CR_meta=0.9, rng=None, verbose=False,
                     return_population=False):
    """Returns (best_gene, best_fitness, theta_best).
    return_population=True (added 23/11/2026, Scenario_GuardVariants) also returns the
    decoded final Evolver population and its fitness; the run itself is unchanged."""
    rng = np.random.default_rng() if rng is None else rng
    dim = gene_length(num_sats, num_aps, num_ues)
    shot_seed = int(rng.integers(2**31))            # one-shot: shared by all executors
    best = {"gene": None, "fit": -np.inf}

    def execute(u, iters):
        init_rng = np.random.default_rng(shot_seed)
        init_pop = init_rng.random((base_pop, dim))
        gene, fit, _ = run_pde(obj_func, dim, iters, base_pop, decode(u),
                               rng=np.random.default_rng(shot_seed + 1),
                               init_pop=init_pop, jitter=0.0)
        if fit > best["fit"]:
            best["gene"], best["fit"] = gene, fit
        return fit

    P = PAPER_LB + rng.random((meta_pop, 6)) * (PAPER_UB - PAPER_LB)
    fit = np.array([execute(P[i], base_iters) for i in range(meta_pop)])
    for g in range(1, meta_iters + 1):
        iters = power_up * base_iters if g == meta_iters else base_iters
        for i in range(meta_pop):
            r1, r2, r3 = rng.choice([j for j in range(meta_pop) if j != i], 3,
                                    replace=False)
            mutant = np.clip(P[r1] + F_meta * (P[r2] - P[r3]), PAPER_LB, PAPER_UB)
            mask = rng.random(6) <= CR_meta
            mask[rng.integers(6)] = True
            trial = np.where(mask, mutant, P[i])
            tf = execute(trial, iters)
            if tf >= fit[i]:
                P[i], fit[i] = trial, tf
        if verbose:
            print(f"  [paper evolver] iter {g}/{meta_iters}  best = {fit.max():.4f}")
    out = (best["gene"], float(best["fit"]), decode(P[int(np.argmax(fit))]))
    if return_population:
        return out + (np.array([decode(p) for p in P]), fit.copy())
    return out
