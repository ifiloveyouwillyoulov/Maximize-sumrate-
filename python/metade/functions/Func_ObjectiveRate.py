"""Problem 1 - sum-rate maximisation, Mbps.

Mirror of matlab/functions/Func_ObjectiveRate.m"""

import numpy as np

from .build_rate_model import RateModel
from ._rate_helper import _decode_and_rate


def sum_rate(individual, rm: RateModel, power_fmax):
    """Problem 1 — total throughput, Mbps."""
    _, _, r = _decode_and_rate(individual, rm, power_fmax)
    return float(np.sum(r))
