"""Problem 5 - sum-rate with a soft per-AP backhaul capacity cap.

C_backhaul = 50 Mbps per AP, lambda = 1 - calibrated, not placeholders.
Problem 2 prices backhaul POWER but never caps backhaul THROUGHPUT; this
closes that gap.

Mirror of matlab/functions/Func_ObjectiveRate_BackhaulConstrained.m"""

import numpy as np

from .build_rate_model import RateModel
from ._rate_helper import _decode_and_rate


def backhaul_constrained(individual, rm: RateModel, power_fmax,
                         c_backhaul=50.0, lam=1.0):
    """Problem 5 — sum-rate with a soft per-AP capacity cap, Mbps."""
    A, _, r = _decode_and_rate(individual, rm, power_fmax)
    load = A[:, rm.S:].T @ r
    return float(np.sum(r)) - lam * float(np.sum(np.maximum(0.0, load - c_backhaul)))
