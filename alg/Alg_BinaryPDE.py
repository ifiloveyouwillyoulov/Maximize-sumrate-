"""Parameterised DE with a logical (binary) operator on the association bits.

Same theta = [F, CR, bl, br, dn, cs] and the same loop as Alg_PDE, but the
gene is treated by type, as the GA does:

    bits  (first n_bin entries, kept in {0, 1})
          d = (x_br XOR x_bl)  OR  OR_{j=1..dn} (x_r1 XOR x_r2)
          v = x_bl XOR (d AND rand < F)          - a bit moves only where the
                                                   population disagrees
    power (last entries)  v = x_bl + F (x_br - x_bl + sum (x_r1 - x_r2))

Crossover is the theta scheme on the whole vector; after an arithmetic
crossover the bits are thresholded back to {0, 1}. The initial bits are the
thresholded initial population, so the first generation has exactly the
fitness the continuous PDE starts from.
"""

import numpy as np

from .Alg_PDE import _clip01, _crossover, _select_base


def run_binary_pde(obj_func, dim, n_bin, generations, pop_size, theta, rng=None,
                   init_pop=None):
    """Returns (best_gene, best_fitness, convergence)."""
    rng = np.random.default_rng() if rng is None else rng
    F, CR = float(theta[0]), float(theta[1])
    bl, br, dn, cs = (int(round(x)) for x in theta[2:6])

    pop = rng.random((pop_size, dim)) if init_pop is None else init_pop.copy()
    pop[:, :n_bin] = (pop[:, :n_bin] >= 0.5).astype(float)
    fit = np.array([obj_func(ind) for ind in pop])
    conv = np.zeros(generations)

    for g in range(generations):
        for i in range(pop_size):
            base_l = _select_base(pop, fit, i, bl, rng)
            base_r = _select_base(pop, fit, i, br, rng)
            moved = base_r[:n_bin] != base_l[:n_bin]
            diff = np.zeros(dim - n_bin)
            for _ in range(dn):
                r1, r2 = rng.integers(pop_size), rng.integers(pop_size)
                while r2 == r1:
                    r2 = rng.integers(pop_size)
                moved |= pop[r1, :n_bin] != pop[r2, :n_bin]
                diff += pop[r1, n_bin:] - pop[r2, n_bin:]
            v = np.empty(dim)
            flip = moved & (rng.random(n_bin) < F)
            v[:n_bin] = np.where(flip, 1.0 - base_l[:n_bin], base_l[:n_bin])
            v[n_bin:] = _clip01(base_l[n_bin:] + F * (base_r[n_bin:] - base_l[n_bin:] + diff))
            trial = _crossover(pop[i], v, CR, cs, rng)
            trial[:n_bin] = (trial[:n_bin] >= 0.5).astype(float)
            tf = obj_func(trial)
            if tf >= fit[i]:
                pop[i], fit[i] = trial, tf
        conv[g] = fit.max()

    b = int(np.argmax(fit))
    return pop[b].copy(), float(fit[b]), conv
