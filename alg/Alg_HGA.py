"""Hybrid GA - identical to GA except the mutation parent is always the current
best (tournament size = pop_size), i.e. elitist local search.

Mirror of matlab/alg/Alg_HGA.m"""

from .Alg_GA import run_ga


def run_hga(obj_func, *args, **kwargs):
    kwargs["elitist_mutation"] = True
    return run_ga(obj_func, *args, **kwargs)
