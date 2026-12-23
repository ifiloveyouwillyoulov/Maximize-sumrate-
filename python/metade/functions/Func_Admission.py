"""Admission control with the 4.5 Mbps floor (Sunday 14/12/2026, future-work item 2).

When every user's uplink reaches every receiver (METADE_INTERFERENCE=all), the floor of main6
can rarely be met for all users from 60/125 upwards (PROGRESS §34). A real network then admits
only some users. Here a user is admitted if at least one of its links is on; a user with no
link does not transmit (its power is set to 0, so it causes no interference).

    J = C * N_ok + sum of the rates of the N_ok users that reach r_min,   C = 1e5 Mbps

so more users at the floor always wins (C is far above any sum rate here), and the sum rate
of those users breaks ties. Admitted users below the floor add nothing (they only cost
interference), so a good solver learns to switch them off.
"""
import numpy as np

from .build_rate_model import RateModel
from .decode import decode
from .Func_MinRateConstrained import R_MIN_ITU

C_USER = 1e5


def admission_rates(individual, rm: RateModel, power_fmax):
    A, p = decode(individual, rm.S, rm.M, rm.K, power_fmax)
    p = p * (A.sum(1) > 0)                       # unlinked users stay silent
    return A, p, rm.rates(A, p)


def admission(individual, rm: RateModel, power_fmax, r_min=R_MIN_ITU):
    _, _, r = admission_rates(individual, rm, power_fmax)
    ok = r >= r_min
    return float(C_USER * ok.sum() + r[ok].sum())
