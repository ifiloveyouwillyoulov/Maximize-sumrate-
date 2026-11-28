"""Particle swarm optimization baseline."""

import numpy as np


def run_pso(obj_func, num_sats, num_aps, num_ues, generations=300,
            pop_size=20, w=0.7, c1=1.5, c2=1.5, rng=None, verbose=False):
    """Continuous PSO on the real-coded association/power gene."""
    rng = np.random.default_rng() if rng is None else rng
    dim = num_ues * (num_sats + num_aps + 1)
    position = rng.random((pop_size, dim))
    velocity = np.zeros_like(position)
    fitness = np.array([obj_func(ind) for ind in position], dtype=float)
    personal_position = position.copy()
    personal_fitness = fitness.copy()
    global_index = int(np.argmax(fitness))
    best_position = position[global_index].copy()
    best_fitness = float(fitness[global_index])
    convergence = np.empty(generations)

    for generation in range(generations):
        r1 = rng.random((pop_size, dim))
        r2 = rng.random((pop_size, dim))
        velocity = (w * velocity + c1 * r1 * (personal_position - position)
                    + c2 * r2 * (best_position - position))
        position = np.clip(position + velocity, 0.0, 1.0)
        fitness = np.array([obj_func(ind) for ind in position], dtype=float)
        improved = fitness > personal_fitness
        personal_position[improved] = position[improved]
        personal_fitness[improved] = fitness[improved]
        current = int(np.argmax(fitness))
        if fitness[current] > best_fitness:
            best_position = position[current].copy()
            best_fitness = float(fitness[current])
        convergence[generation] = best_fitness
        if verbose and (generation == 0 or (generation + 1) % 50 == 0):
            print(f"    gen {generation + 1:4d}  best = {best_fitness:.4f}")

    return best_position, best_fitness, convergence
