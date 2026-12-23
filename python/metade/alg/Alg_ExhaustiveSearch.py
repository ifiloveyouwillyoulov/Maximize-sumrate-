"""Small-instance association brute force plus power grid search."""

import itertools
import numpy as np


def run_exhaustive_search(obj_func, num_sats, num_aps, num_ues,
                          grid_levels=5):
    """Enumerate one serving station per UE and a discrete power grid.

    This mirrors the recovered MATLAB routine. It is deliberately restricted to
    tiny instances and is not a global search over all 2^(K(S+M)) topologies.
    """
    stations = num_sats + num_aps
    dim_assoc = num_ues * stations
    power_grid = np.linspace(0.0, 1.0, grid_levels)
    best_gene = None
    best_fitness = -np.inf

    for selected in itertools.product(range(stations), repeat=num_ues):
        association = np.zeros(dim_assoc)
        for ue, station in enumerate(selected):
            association[ue * stations + station] = 1.0
        for power in itertools.product(power_grid, repeat=num_ues):
            gene = np.r_[association, power]
            fitness = float(obj_func(gene))
            if fitness > best_fitness:
                best_gene, best_fitness = gene.copy(), fitness
    return best_gene, best_fitness
