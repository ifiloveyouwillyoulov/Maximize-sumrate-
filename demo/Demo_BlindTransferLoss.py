"""Fair blind-transfer loss benchmark at matched production budget.

For every target realization j, self and transferred theta are evaluated with
exactly the same Stage-2 initial population and random stream. This removes the
old bias where self and transfer used unrelated stochastic executor runs.

The default pairwise experiment learns one theta per realization, then measures
all ordered source -> target transfers. The resulting matrix answers how much
fitness can be lost by blind reuse of theta from another channel.
"""

import json
import os
import time

import numpy as np

from ..alg import metade_evolver
from ..alg.Alg_PDE import run_pde
from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, build_channel


def _matched_executor(obj_func, dim, generations, pop_size, theta, seed):
    """Evaluate one theta using a reproducible executor trajectory."""
    init_rng = np.random.default_rng(seed)
    init_pop = init_rng.random((pop_size, dim))
    executor_rng = np.random.default_rng(seed + 1)
    _, fitness, convergence = run_pde(
        obj_func, dim, generations, pop_size, theta,
        rng=executor_rng, init_pop=init_pop, jitter=0.05)
    return float(fitness), convergence


def run(objective="sumrate", n_realizations=20, generations=300,
        pop_size=20, profile="BALANCED_1TO2H_2026Q1", seed0=100,
        pairwise=True, save=True):
    """Measure matched blind-transfer loss.

    ``pairwise=True`` computes every ordered source -> target pair. With
    ``False``, theta from realization 0 is blindly reused on all targets.
    """
    meta_iters, meta_pop, base_iters = {
        "BASELINE_2026Q1": (50, 20, 100),
        "BALANCED_1TO2H_2026Q1": (24, 12, 60),
        "EE_OPTIMIZED_2026Q1": (40, 18, 90),
        "FASTER_2026Q1": (18, 12, 45),
        "DIAGNOSTIC": (4, 6, 10),
    }[profile]
    dim = K * (S + M + 1)
    models = [build_channel(seed0 + r) for r in range(n_realizations)]
    objectives = [make_objective(objective, model, PMAX) for model in models]
    thetas = []
    meta_fitness = []
    started = time.time()

    print(f"=== Matched blind-transfer loss: {objective} ===")
    print(f"realizations={n_realizations}, executor={pop_size}x{generations}, "
          f"pairwise={pairwise}")
    for target, obj_func in enumerate(objectives):
        theta, score = metade_evolver(
            obj_func, dim, meta_iters, meta_pop, base_iters, pop_size,
            rng=np.random.default_rng(seed0 + 2000 + target),
            common_random=True)
        thetas.append(theta)
        meta_fitness.append(float(score))
        print(f"  learned theta {target + 1}/{n_realizations} "
              f"meta-score={score:.4f} [{time.time() - started:.0f}s]")

    loss = np.full((n_realizations, n_realizations), np.nan)
    self_fitness = np.full(n_realizations, np.nan)
    transferred_fitness = np.full((n_realizations, n_realizations), np.nan)
    for target, obj_func in enumerate(objectives):
        stage2_seed = seed0 + 100000 + target
        self_fitness[target], _ = _matched_executor(
            obj_func, dim, generations, pop_size, thetas[target], stage2_seed)
        sources = range(n_realizations) if pairwise else (0,)
        for source in sources:
            if source == target:
                transferred_fitness[source, target] = self_fitness[target]
                continue
            transferred, _ = _matched_executor(
                obj_func, dim, generations, pop_size, thetas[source], stage2_seed)
            transferred_fitness[source, target] = transferred
            loss[source, target] = 100.0 * (
                self_fitness[target] - transferred) / max(abs(self_fitness[target]), 1e-12)

    observed = loss[~np.isnan(loss)]
    summary = {
        "objective": objective,
        "realizations": n_realizations,
        "pairwise": pairwise,
        "generations": generations,
        "population": pop_size,
        "median_loss": float(np.median(observed)) if observed.size else None,
        "mean_loss": float(np.mean(observed)) if observed.size else None,
        "p90_loss": float(np.percentile(observed, 90)) if observed.size else None,
        "worst_loss": float(np.max(observed)) if observed.size else None,
        "best_gain": float(np.min(observed)) if observed.size else None,
        "seconds": time.time() - started,
    }
    print("--- matched transfer loss (%) ---")
    print(json.dumps(summary, indent=2))

    if save:
        np.savez(result_path(f"blind_transfer_{objective}.npz"),
                 loss=loss, self_fitness=self_fitness,
                 transferred_fitness=transferred_fitness,
                 thetas=np.asarray(thetas), meta_fitness=np.asarray(meta_fitness))
        with open(result_path(f"blind_transfer_{objective}.json"), "w",
                  encoding="utf-8") as handle:
            json.dump(summary, handle, indent=2)
    return summary


if __name__ == "__main__":
    run()
