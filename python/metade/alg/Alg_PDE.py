"""Parameterised Differential Evolution.

    theta = [F, CR, bl, br, dn, cs]
    v = x_bl + F ( x_br - x_bl + sum_{j=1..dn} (x_r1 - x_r2) )

That generic form reproduces both recovered GECCO operators exactly:
    bl=current, br=best, dn=1 -> X + F(X_best - X + X_r1 - X_r2)
    bl=best,    br=best, dn=1 -> X_best + F(X_r1 - X_r2)

Mirror of matlab/alg/Alg_PDE.m"""

import numpy as np


def _clip01(x):
    return np.clip(x, 0.0, 1.0)


def _select_base(pop, fit, i, kind, rng, p_rate=0.1):
    """kind: 1 = rand, 2 = best, 3 = pbest, 4 = current."""
    n = pop.shape[0]
    if kind == 4:
        return pop[i]
    if kind == 2:
        return pop[int(np.argmax(fit))]
    if kind == 3:
        top = max(1, int(np.ceil(p_rate * n)))
        cand = np.argsort(-fit)[:top]
        return pop[int(rng.choice(cand))]
    return pop[int(rng.integers(n))]


def _crossover(target, mutant, cr, scheme, rng):
    """scheme: 1 = binomial, 2 = exponential, 3 = arithmetic."""
    d = target.size
    if scheme == 3:                                   # arithmetic
        k = rng.random()
        return _clip01(k * mutant + (1.0 - k) * target)
    j_rand = int(rng.integers(d))
    if scheme == 2:
        out = target.copy()                                   # exponential
        j = int(rng.integers(d))
        L = 0
        while True:
            out[j] = mutant[j]
            j = (j + 1) % d
            L += 1
            if rng.random() >= cr or L >= d:
                break
        out[j_rand] = mutant[j_rand]
        return _clip01(out)
    mask = rng.random(d) <= cr                        # binomial
    mask[j_rand] = True
    # 14/12/2026: np.where instead of masked assignment + clip; same random numbers and
    # same result (target and mutant are already in [0, 1]), about 4x faster.
    return np.where(mask, mutant, target)


def run_pde(obj_func, dim, generations, pop_size, theta, rng=None,
            init_pop=None, jitter=0.05, verbose=False, return_population=False):
    """
    theta = [F, CR, bl, br, dn, cs]

        v = x_bl + F ( x_br - x_bl + sum_{j=1..dn} (x_r1 - x_r2) )

    Returns (best_gene, best_fitness, convergence).
    """
    rng = np.random.default_rng() if rng is None else rng
    F = float(theta[0])
    CR = float(theta[1])
    bl = int(round(theta[2]))
    br = int(round(theta[3]))
    dn = int(round(theta[4]))
    cs = int(round(theta[5]))

    pop = rng.random((pop_size, dim)) if init_pop is None else init_pop.copy()
    fit = np.array([obj_func(ind) for ind in pop])
    conv = np.zeros(generations)

    for g in range(generations):
        for i in range(pop_size):
            base_l = _select_base(pop, fit, i, bl, rng)
            base_r = _select_base(pop, fit, i, br, rng)
            diff = np.zeros(dim)
            for _ in range(dn):
                r1, r2 = rng.integers(pop_size), rng.integers(pop_size)
                while r2 == r1:
                    r2 = rng.integers(pop_size)
                diff += pop[r1] - pop[r2]
            v = base_l + F * (base_r - base_l + diff)
            if jitter and rng.random() <= jitter:
                v = v + rng.normal(0.0, 0.05, dim)
            v = _clip01(v)
            trial = _crossover(pop[i], v, CR, cs, rng)
            tf = obj_func(trial)
            if tf >= fit[i]:
                pop[i], fit[i] = trial, tf
        conv[g] = fit.max()
        if verbose and (g == 0 or (g + 1) % 50 == 0):
            print(f"    gen {g+1:4d}  best = {conv[g]:.4f}")

    b = int(np.argmax(fit))
    if return_population:           # 14/12/2026, warm start across channel frames
        return pop[b].copy(), float(fit[b]), conv, pop.copy(), fit.copy()
    return pop[b].copy(), float(fit[b]), conv
