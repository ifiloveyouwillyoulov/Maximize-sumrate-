"""Stage 1 - the Evolver. DE/rand/1/bin over theta = [F, CR, bl, br, dn, cs].
Every theta is scored by running a PDE executor on the real problem.

Mirror of matlab/alg/Alg_MetaDE_Core.m"""

import numpy as np

from .Alg_PDE import run_pde


THETA_LB = np.array([0.65, 0.7, 1, 1, 1, 1])


THETA_UB = np.array([0.95, 1.0, 3, 3, 3, 3])   # bl, br <= 3: `current` (4) off by default, see Demo_Convergence_Rate_Current


PROFILES = {
    # name: (meta_iters, meta_pop_size, base_iters)
    "BASELINE_2026Q1":        (50, 20, 100),
    "BALANCED_1TO2H_2026Q1":  (24, 12, 60),
    "EE_OPTIMIZED_2026Q1":    (40, 18, 90),
    "FASTER_2026Q1":          (18, 12, 45),
    "DIAGNOSTIC":             (4,  6,  10),
}


def metade_evolver(obj_func, dim, meta_iters, meta_pop, base_iters, base_pop,
                   rng=None, verbose=False, common_random=True):
    """
    Stage 1 — DE/rand/1/bin over theta = [F, CR, bl, br, dn, cs].
    Each theta is scored by running a PDE executor for base_iters generations.
    When ``common_random`` is true, every theta is scored with the same
    initial population and stochastic PDE stream. This is the one-shot/common-
    random-number comparison used to prevent the Evolver from selecting theta
    because of a lucky executor run.

    Returns (theta_star, best_meta_fitness).
    """
    rng = np.random.default_rng() if rng is None else rng
    lb, ub = THETA_LB, THETA_UB
    P = lb + rng.random((meta_pop, 6)) * (ub - lb)

    common_seed = 271828 if common_random else None

    def score(theta, r):
        if common_random:
            local_rng = np.random.default_rng(common_seed)
            init_pop = local_rng.random((base_pop, dim))
            _, f, _ = run_pde(obj_func, dim, base_iters, base_pop, theta,
                               rng=local_rng, init_pop=init_pop, jitter=0.05)
            return f
        _, f, _ = run_pde(obj_func, dim, base_iters, base_pop, theta, rng=r,
                          jitter=0.05)
        return f

    fit = np.array([score(P[i], rng) for i in range(meta_pop)])

    for it in range(meta_iters):
        for i in range(meta_pop):
            idx = [j for j in range(meta_pop) if j != i]
            r1, r2, r3 = rng.choice(idx, size=3, replace=False)
            mutant = P[r1] + 0.5 * (P[r2] - P[r3])
            mutant = np.clip(mutant, lb, ub)
            mask = rng.random(6) <= 0.9
            mask[rng.integers(6)] = True
            trial = np.where(mask, mutant, P[i])
            tf = score(trial, rng)
            if tf >= fit[i]:
                P[i], fit[i] = trial, tf
        if verbose:
            print(f"  [evolver] iter {it+1}/{meta_iters}  best = {fit.max():.4f}")

    b = int(np.argmax(fit))
    return P[b].copy(), float(fit[b])
