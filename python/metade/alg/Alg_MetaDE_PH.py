"""MetaDE with a progressive horizon (MetaDE-PH), Sunday 14/12/2026 (future-work item 4).

Same Evolver, executor, one-shot seed and output (best solution of any executor) as
Alg_MetaDE_Paper. Only the executor horizon changes, in stages:
    stage   horizon   Evolver iterations (the first one of a stage re-evaluates the parents)
    A        30        12  (initial population + 11)
    B        90         6  (re-evaluation + 5)
    C       300         2  (re-evaluation + 1)
Calls: 12 * 20 * (12*31 + 6*91 + 2*301) = 364,800 <= 365,040 of the paper setting, so the
comparison is at (slightly less than) equal budget. Within a stage every comparison is between
runs of the same length, which removes the short-horizon bias of comparing 60-generation runs
only (main6, Limitations (iii)).
"""
import numpy as np

from ..functions.gene_length import gene_length
from .Alg_MetaDE_Paper import PAPER_LB, PAPER_UB, decode
from .Alg_PDE import run_pde

STAGES = ((30, 12), (90, 6), (300, 2))


def ph_budget(stages=STAGES, meta_pop=12, base_pop=20):
    return meta_pop * base_pop * sum(n * (h + 1) for h, n in stages)


def run_metade_ph(obj_func, num_sats, num_aps, num_ues, meta_pop=12, base_pop=20,
                  stages=STAGES, F_meta=0.5, CR_meta=0.9, rng=None):
    """Returns (best_gene, best_fitness, theta_best)."""
    rng = np.random.default_rng() if rng is None else rng
    dim = gene_length(num_sats, num_aps, num_ues)
    shot_seed = int(rng.integers(2**31))
    best = {"gene": None, "fit": -np.inf}

    def execute(u, iters):
        init_pop = np.random.default_rng(shot_seed).random((base_pop, dim))
        gene, fit, _ = run_pde(obj_func, dim, iters, base_pop, decode(u),
                               rng=np.random.default_rng(shot_seed + 1),
                               init_pop=init_pop, jitter=0.0)
        if fit > best["fit"]:
            best["gene"], best["fit"] = gene, fit
        return fit

    P = PAPER_LB + rng.random((meta_pop, 6)) * (PAPER_UB - PAPER_LB)
    for h, n in stages:
        fit = np.array([execute(P[i], h) for i in range(meta_pop)])   # (re-)evaluate parents
        for _ in range(n - 1):
            for i in range(meta_pop):
                r1, r2, r3 = rng.choice([j for j in range(meta_pop) if j != i], 3, replace=False)
                mutant = np.clip(P[r1] + F_meta * (P[r2] - P[r3]), PAPER_LB, PAPER_UB)
                mask = rng.random(6) <= CR_meta
                mask[rng.integers(6)] = True
                trial = np.where(mask, mutant, P[i])
                tf = execute(trial, h)
                if tf >= fit[i]:
                    P[i], fit[i] = trial, tf
    return best["gene"], float(best["fit"]), decode(P[int(np.argmax(fit))])
