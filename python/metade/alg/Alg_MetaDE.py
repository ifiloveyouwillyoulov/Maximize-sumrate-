"""MetaDE WITHOUT transfer - the Evolver runs from scratch on every call.

This is the honest baseline for Transfer Learning: same algorithm, same Stage-2
budget, but Stage 1 is paid every single run.

    Stage 1  345,600 objective calls   <- what Transfer Learning removes
    Stage 2    6,000 objective calls

Mirror of matlab/Algorithms/Alg_MetaDE.m
"""

from .Alg_MetaDE_WithTransfer import run_metade


def run_metade_fresh(obj_func, num_sats, num_aps, num_ues, generations=300,
                     pop_size=20, profile="BALANCED_1TO2H_2026Q1",
                     rng=None, verbose=False):
    """Equivalent to run_metade(..., reuse_theta=None)."""
    return run_metade(obj_func, num_sats, num_aps, num_ues, generations,
                      pop_size, reuse_theta=None, profile=profile,
                      rng=rng, verbose=verbose)
