"""Problem 4 - sum-rate with a soft per-user rate floor.

R_min = 3 Mbps, lambda = 10 - calibrated from a baseline probe on Problem 1
that measured a median per-user rate of 0.00 Mbps, not placeholders.
Soft penalty, not a hard cutoff: GA/DE need a gradient back toward feasibility,
not a cliff.

Mirror of matlab/functions/Func_ObjectiveRate_QoS.m"""

import numpy as np

from .build_rate_model import RateModel
from ._rate_helper import _decode_and_rate


def qos_constrained(individual, rm: RateModel, power_fmax,
                    r_min=3.0, lam=10.0):
    """Problem 4 — sum-rate with a soft per-user rate floor, Mbps."""
    _, _, r = _decode_and_rate(individual, rm, power_fmax)
    return float(np.sum(r)) - lam * float(np.sum(np.maximum(0.0, r_min - r)))
