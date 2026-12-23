"""Adaptive IDE baseline with archive and two mutation operators."""

import numpy as np


def _pbest(pop, fitness, count, rng):
    top = np.argsort(-fitness)[:count]
    return pop[int(rng.choice(top))]


def _archive_vector(pop, archive, rng):
    pool = np.vstack((pop, archive)) if len(archive) else pop
    return pool[int(rng.integers(len(pool)))]


def run_ide(obj_func, num_sats, num_aps, num_ues, generations=300,
            pop_size=20, pbest_rate=0.1, archive_size=100, memory_size=5,
            rng=None, verbose=False):
    """Run the corrected MATLAB IDE design on [0, 1] genes."""
    rng = np.random.default_rng() if rng is None else rng
    dim = num_ues * (num_sats + num_aps + 1)
    pop = rng.random((pop_size, dim))
    pop[0] = 1.0
    fitness = np.array([obj_func(ind) for ind in pop], dtype=float)
    archive = []
    pbest_count = max(1, round(pbest_rate * pop_size))
    memory_f = np.full((2, memory_size), 0.2)
    memory_cr = np.ones((2, memory_size))
    operator_best = 0
    applications = np.ones(2)
    successes = np.zeros(2)
    convergence = np.empty(generations)

    for generation in range(generations):
        order = np.argsort(-fitness)
        pop, fitness = pop[order], fitness[order]
        old_pop, old_fit = pop.copy(), fitness.copy()
        applied = np.zeros(2)
        improved = [[], []]
        sf = [[], []]
        scr = [[], []]

        for i in range(pop_size):
            opcode = operator_best if rng.random() < 0.8 else int(rng.integers(2))
            memory_index = int(rng.integers(memory_size))
            F = memory_f[opcode, memory_index]
            while F <= 0:
                F = memory_f[opcode, memory_index] + 0.1 * np.tan(np.pi * (rng.random() - 0.5))
            F = min(F, 1.0)
            CR = np.clip(memory_cr[opcode, memory_index] + 0.1 * rng.standard_normal(), 0.0, 1.0)
            pbest = _pbest(old_pop, old_fit, pbest_count, rng)
            choices = np.delete(np.arange(pop_size), i)
            r1, r2 = rng.choice(choices, 2, replace=False)
            donor = _archive_vector(old_pop, archive, rng)
            if opcode == 0:
                mutant = pbest + F * (old_pop[r1] - donor)
            else:
                mutant = old_pop[i] + F * (pbest - old_pop[i] + old_pop[r1] - donor)
            mutant = np.clip(mutant, 0.0, 1.0)
            mask = rng.random(dim) <= CR
            mask[rng.integers(dim)] = True
            trial = np.where(mask, mutant, old_pop[i])
            trial_fit = float(obj_func(trial))
            applied[opcode] += 1
            if trial_fit >= old_fit[i]:
                if len(archive) < archive_size:
                    archive.append(old_pop[i].copy())
                else:
                    archive[int(rng.integers(archive_size))] = old_pop[i].copy()
                pop[i], fitness[i] = trial, trial_fit
                if trial_fit > old_fit[i]:
                    successes[opcode] += 1
                    improved[opcode].append(trial_fit - old_fit[i])
                    sf[opcode].append(F)
                    scr[opcode].append(CR)

        for opcode in range(2):
            if improved[opcode]:
                weights = np.asarray(improved[opcode])
                weights /= weights.sum()
                memory_index = generation % memory_size
                memory_f[opcode, memory_index] = np.sum(weights * np.asarray(sf[opcode]) ** 2) / np.sum(weights * np.asarray(sf[opcode]))
                memory_cr[opcode, memory_index] = np.sum(weights * np.asarray(scr[opcode]) ** 2) / np.sum(weights * np.asarray(scr[opcode]))
        applications += applied
        if (generation + 1) % 10 == 0:
            rates = successes / applications
            operator_best = int(np.argmax(rates))
            successes[:] = 0.0
            applications[:] = 1.0
        convergence[generation] = fitness.max()
        if verbose and (generation == 0 or (generation + 1) % 50 == 0):
            print(f"    gen {generation + 1:4d}  best = {convergence[generation]:.4f}")

    best = int(np.argmax(fitness))
    return pop[best].copy(), float(fitness[best]), convergence
