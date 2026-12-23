"""Shared decode + rate helper for the objective functions."""

import numpy as np

from .build_rate_model import RateModel
from .decode import decode


def _decode_and_rate(individual, rm: RateModel, power_fmax):
    A, p = decode(individual, rm.S, rm.M, rm.K, power_fmax)
    return A, p, rm.rates(A, p)
