"""Objective lookup + diagnostics helpers."""

import numpy as np

from .build_rate_model import RateModel
from ._rate_helper import _decode_and_rate
from .Func_ObjectiveRate import sum_rate
from .Func_EnergyEfficiency import energy_efficiency
from .Func_ObjectiveRate_Geomean import geometric_mean
from .Func_ObjectiveRate_QoS import qos_constrained
from .Func_ObjectiveRate_BackhaulConstrained import backhaul_constrained
from .Func_MinRateConstrained import R_MIN_ITU, sumrate_min_rate, sumrate_min_rate_outage
from .Func_Admission import admission


OBJECTIVES = {
    "sumrate": sum_rate,
    "ee": energy_efficiency,
    "geomean": geometric_mean,
    "qos": qos_constrained,
    "backhaul": backhaul_constrained,
    "sumrate_minrate45": lambda ind, rm, p: sumrate_min_rate(ind, rm, p, r_min=R_MIN_ITU),
    "sumrate_minrate45_p95": sumrate_min_rate_outage,       # <= 5 % of users may miss 4.5 Mbps
    "admission45": admission,                               # 14/12/2026: max users at 4.5 Mbps, then sum rate
}


def make_objective(name, rm: RateModel, power_fmax, **kwargs):
    """Return f(gene) -> float, the form the optimisers expect."""
    fn = OBJECTIVES[name]
    return lambda ind: fn(ind, rm, power_fmax, **kwargs)


def per_user_rates(individual, rm: RateModel, power_fmax):
    """Helper for diagnostics: the per-user rate vector of a solution."""
    _, _, r = _decode_and_rate(individual, rm, power_fmax)
    return r


def per_ap_load(individual, rm: RateModel, power_fmax):
    """Helper for diagnostics: aggregate rate routed through each AP."""
    A, _, r = _decode_and_rate(individual, rm, power_fmax)
    return A[:, rm.S:].T @ r
