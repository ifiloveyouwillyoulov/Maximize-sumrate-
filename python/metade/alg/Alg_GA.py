"""Genetic Algorithm - split-gene operators, tournament size 3.

Mirror of matlab/alg/Alg_GA.m"""

import numpy as np

from .binary_operators import binary_crossover, bitflip_mutation, tournament
from .polynomial_mutation import polynomial_mutation
from .sb_crossover import sbx


def _init_population(pop_size, n_bin, n_real, rng, seed_full=True):
    pop = np.empty((pop_size, n_bin + n_real))
    pop[:, :n_bin] = (rng.random((pop_size, n_bin)) < 0.5).astype(float)
    pop[:, n_bin:] = rng.random((pop_size, n_real))
    if seed_full:
        pop[0, :] = 1.0                  # full connection, full power
    return pop


def run_ga(obj_func, num_sats, num_aps, num_ues, generations=300, pop_size=20,
           rng=None, elitist_mutation=False, pc=0.8, pm=0.2, mu=0.02,
           eta_c=15.0, eta_m=20.0, seed_full=True, verbose=False):
    """
    GA  (elitist_mutation=False, tournament size 3)
    HGA (elitist_mutation=True,  tournament size = pop_size -> always the best)

    Returns (best_gene, best_fitness, convergence) where convergence[g] is the
    best fitness after generation g.
    """
    rng = np.random.default_rng() if rng is None else rng
    n_bin = num_ues * (num_sats + num_aps)
    n_real = num_ues
    tsize = pop_size if elitist_mutation else 3

    pop = _init_population(pop_size, n_bin, n_real, rng, seed_full)
    fit = np.array([obj_func(ind) for ind in pop])

    nc = 2 * int(round(pc * pop_size / 2))
    nm = int(round(pm * pop_size))
    conv = np.zeros(generations)

    for g in range(generations):
        children = []
        for _ in range(nc // 2):
            i1 = tournament(fit, 3, rng)
            i2 = tournament(fit, 3, rng)
            p1, p2 = pop[i1], pop[i2]
            b1, b2 = binary_crossover(p1[:n_bin], p2[:n_bin], rng)
            r1, r2 = sbx(p1[n_bin:], p2[n_bin:], rng, eta_c)
            children.append(np.r_[b1, r1])
            children.append(np.r_[b2, r2])

        mutants = []
        for _ in range(nm):
            i = tournament(fit, tsize, rng)
            p = pop[i]
            b = bitflip_mutation(p[:n_bin], rng, mu)
            r = polynomial_mutation(p[n_bin:], rng, eta_m)
            mutants.append(np.r_[b, r])

        new = np.array(children + mutants)
        new_fit = np.array([obj_func(ind) for ind in new])

        merged = np.vstack([pop, new])
        merged_fit = np.r_[fit, new_fit]
        order = np.argsort(-merged_fit)[:pop_size]
        pop, fit = merged[order], merged_fit[order]

        conv[g] = fit[0]
        if verbose and (g == 0 or (g + 1) % 50 == 0):
            print(f"    gen {g+1:4d}  best = {fit[0]:.4f}")

    return pop[0].copy(), float(fit[0]), conv
