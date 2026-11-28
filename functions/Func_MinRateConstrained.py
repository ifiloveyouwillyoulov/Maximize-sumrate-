"""Sum-rate and EE with a HARD per-user rate floor ("no user left behind").

Feasibility-first scalarisation, so every optimiser works unchanged:

    feasible   (every R_k >= r_min)   ->  the objective value (> 0)
    infeasible                        ->  -sum_k max(0, r_min - R_k)  (< 0)

Any feasible solution beats any infeasible one, and infeasible solutions are
ranked by how far they are from feasibility. Unlike Problem 4
(Func_ObjectiveRate_QoS, soft penalty), a returned solution with a positive
value is guaranteed to give every user at least r_min.

r_min = 3 Mbps, the same floor as Problem 4.

R_MIN_ITU = 4.5 Mbps is the standards-based floor (05/11/2026): the IMT-2020
minimum requirement for the 5th-percentile user spectral efficiency, Rural-eMBB
uplink, 0.045 bit/s/Hz (Report ITU-R M.2410), times the B = 100 MHz uplink
bandwidth of generatechannel.py. Used by the objective "sumrate_minrate45".
"""

import numpy as np

from .build_rate_model import RateModel
from ._rate_helper import _decode_and_rate
from .Func_EnergyEfficiency import energy_efficiency

R_MIN = 3.0
R_MIN_ITU = 0.045 * 100.0           # bit/s/Hz x MHz = Mbps


def _violation(individual, rm, power_fmax, r_min):
    _, _, r = _decode_and_rate(individual, rm, power_fmax)
    return float(np.sum(np.maximum(0.0, r_min - r))), r


def sumrate_min_rate(individual, rm: RateModel, power_fmax, r_min=R_MIN):
    v, r = _violation(individual, rm, power_fmax, r_min)
    return float(np.sum(r)) if v == 0.0 else -v


def sumrate_min_rate_outage(individual, rm: RateModel, power_fmax, r_min=R_MIN_ITU,
                            outage=0.05):
    """Sum-rate with the floor read as ITU-R M.2410 reads it: a 5th-percentile
    requirement, so up to q = floor(outage * K) users may stay below r_min.

    feasible   (at most q users below r_min)  ->  sum-rate of all users
    infeasible                               ->  -(total shortfall without the q
                                                   largest shortfalls)
    q = 0 (K < 20) gives exactly sumrate_min_rate."""
    _, _, r = _decode_and_rate(individual, rm, power_fmax)
    gap = np.sort(np.maximum(0.0, r_min - r))
    q = int(np.floor(outage * r.size))
    v = float(np.sum(gap[:r.size - q]))
    return float(np.sum(r)) if v == 0.0 else -v


def ee_min_rate(individual, rm: RateModel, power_fmax, r_min=R_MIN):
    v, _ = _violation(individual, rm, power_fmax, r_min)
    return energy_efficiency(individual, rm, power_fmax) if v == 0.0 else -v
