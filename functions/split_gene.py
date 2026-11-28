"""Split a gene into its binary (association) and real (power) halves.

Mirror of matlab/functions/split_gene.m"""

import numpy as np


def split_gene(individual, num_sats, num_aps, num_ues):
    """Return (binary_part, real_part) as flat arrays."""
    n_bin = num_ues * (num_sats + num_aps)
    individual = np.asarray(individual, dtype=float)
    return individual[:n_bin], individual[n_bin:]
