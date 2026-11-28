"""Random-search baseline."""

import numpy as np


def run_random_search(obj_func, num_sats, num_aps, num_ues,
                      evaluations=1000, rng=None):
    """Evaluate random real-coded genes and return the best one."""
    rng = np.random.default_rng() if rng is None else rng
    dim = num_ues * (num_sats + num_aps + 1)
    best_gene = None
    best_fitness = -np.inf
    for _ in range(evaluations):
        gene = rng.random(dim)
        fitness = float(obj_func(gene))
        if fitness > best_fitness:
            best_gene, best_fitness = gene, fitness
    return best_gene, best_fitness
