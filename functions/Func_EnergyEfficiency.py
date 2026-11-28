"""Problem 2 - energy efficiency, bits per Joule.

Verbatim port of the recovered Func_EnergyEfficiency.m, including every power
constant. Note P_AP and P_SAT are constants: they do not depend on the
association at all, so they cannot drive association decisions. The satellite
penalty that does depend on x is the per-bit feeder term P_BT_SAT, 40x the AP
one.

Mirror of matlab/functions/Func_EnergyEfficiency.m"""

import numpy as np

from .build_rate_model import RateModel
from ._rate_helper import _decode_and_rate


ETA_PA = 0.4


P_TC_UE = 0.1


P_TC_AP = 0.2


P_TC_SAT = 0.6


P_0_AP = 0.825


P_BT_AP = 0.25e-9


P_0_SAT = 1.0


P_BT_SAT = 10e-9


def energy_efficiency(individual, rm: RateModel, power_fmax):
    """Problem 2 — bits per Joule. Port of Func_EnergyEfficiency.m."""
    A, p, rate = _decode_and_rate(individual, rm, power_fmax)
    S, M, K, N, P = rm.S, rm.M, rm.K, rm.N, rm.P

    total_bps = float(np.sum(rate)) * 1e6

    p_user = float(np.sum(p / ETA_PA + P_TC_UE))
    p_ap = M * P * P_TC_AP                 # constant, independent of x
    p_sat = S * N * P_TC_SAT               # constant, independent of x

    x_sat, x_ap = A[:, :S], A[:, S:]
    p_fh = float(np.sum(P_0_AP + P_BT_AP * (x_ap.T @ rate) * 1e6))
    p_feeder = float(np.sum(P_0_SAT + P_BT_SAT * (x_sat.T @ rate) * 1e6))

    p_total = p_user + p_ap + p_sat + p_fh + p_feeder
    return total_bps / p_total
