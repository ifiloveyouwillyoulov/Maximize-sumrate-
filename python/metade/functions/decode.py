"""Full decode: binary association matrix + power vector scaled by P_max.
Also the GA/HGA initialisation helper."""

import numpy as np

from .convert_binary import convert_binary
from .gene_length import gene_length
from .individual2matrix import individual2matrix


def decode(individual, num_sats, num_aps, num_ues, power_fmax):
    """Full decode: binary association matrix + scaled power vector."""
    association, power = individual2matrix(individual, num_sats, num_aps, num_ues)
    return convert_binary(association), power * power_fmax


def random_population(pop_size, num_sats, num_aps, num_ues, rng=None,
                      first_all_ones=True):
    """
    Initialisation used by GA/HGA (PAPER_DRAFT_EN.md IV-A):
    individual 1 = all ones (full connection, full power); the rest uniform.
    """
    rng = np.random.default_rng() if rng is None else rng
    L = gene_length(num_sats, num_aps, num_ues)
    pop = rng.random((pop_size, L))
    if first_all_ones:
        pop[0, :] = 1.0
    return pop
