"""Problem 3 - geometric mean of per-user rates.

A single starved user zeroes the whole objective, which is a harder requirement
than any soft penalty. This is the fairness objective of GECCO'24, but there
power was fixed; here it is jointly optimised.

Mirror of matlab/functions/Func_ObjectiveRate_Geomean.m"""

import numpy as np

from .build_rate_model import RateModel
from ._rate_helper import _decode_and_rate


def geometric_mean(individual, rm: RateModel, power_fmax, floor=1e-12):
    """Problem 3 — fairness; a single starved user zeroes the objective."""
    _, _, r = _decode_and_rate(individual, rm, power_fmax)
    if np.any(r <= floor):
        return 0.0
    return float(np.exp(np.mean(np.log(r))))
