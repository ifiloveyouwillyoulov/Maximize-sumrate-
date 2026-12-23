"""Standard differential evolution baseline."""

import numpy as np


def run_sde(obj_func, num_sats, num_aps, num_ues, generations=300,
            pop_size=20, F=0.5, CR=0.9, rng=None, verbose=False):
    """DE/rand/1/bin baseline with the MATLAB gene convention."""
    rng = np.random.default_rng() if rng is None else rng
    dim = num_ues * (num_sats + num_aps + 1)
    pop = rng.random((pop_size, dim))
    pop[0] = 1.0
    fit = np.array([obj_func(ind) for ind in pop], dtype=float)
    best = int(np.argmax(fit))
    convergence = np.empty(generations)

    for generation in range(generations):
        for i in range(pop_size):
            choices = np.delete(np.arange(pop_size), i)
            r1, r2, r3 = rng.choice(choices, 3, replace=False)
            mutant = np.clip(pop[r1] + F * (pop[r2] - pop[r3]), 0.0, 1.0)
            mask = rng.random(dim) <= CR
            mask[rng.integers(dim)] = True
            trial = np.where(mask, mutant, pop[i])
            trial_fit = float(obj_func(trial))
            if trial_fit >= fit[i]:
                pop[i], fit[i] = trial, trial_fit
                if trial_fit > fit[best]:
                    best = i
        convergence[generation] = fit[best]
        if verbose and (generation == 0 or (generation + 1) % 50 == 0):
            print(f"    gen {generation + 1:4d}  best = {fit[best]:.4f}")

    return pop[best].copy(), float(fit[best]), convergence
