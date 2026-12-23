"""Decode a gene into the association matrix and the power vector.

Column order: 0..S-1 satellites, S..S+M-1 APs - the convention
Func_EnergyEfficiency.m uses.

Mirror of matlab/functions/individual2matrix.m"""

import numpy as np


def individual2matrix(individual, num_sats, num_aps, num_ues):
    """
    Decode a gene into:
        association : (K, S+M) real values in [0,1] (NOT yet thresholded,
                      matching the MATLAB function which returns raw values)
        power       : (K,) real values in [0,1] (NOT yet scaled by P_max)

    Column order: columns 0..S-1 are satellites, columns S..S+M-1 are APs.
    This matches Func_EnergyEfficiency.m, which reads AssociationMatrix(k, l)
    for satellite l and AssociationMatrix(k, num_sats + n) for AP n.
    """
    individual = np.asarray(individual, dtype=float)
    n_sat = num_ues * num_sats
    n_bin = num_ues * (num_sats + num_aps)

    x_sat = individual[:n_sat].reshape(num_ues, num_sats)
    x_ap = individual[n_sat:n_bin].reshape(num_ues, num_aps)
    association = np.concatenate([x_sat, x_ap], axis=1)
    power = individual[n_bin:].copy()
    return association, power
