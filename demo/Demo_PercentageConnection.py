"""Connection-type distribution across network scenarios."""

import json
import os

import numpy as np

from ..alg import run_ga, run_hga, run_metade
from ..functions import decode, make_objective
from .common import AREA_KM, N_SAT_ANT, P_AP_ANT, PMAX, result_path
from ..functions import RateModel, default_topology, generate_channel


def _one_run(num_ues, num_aps, num_sats, algorithm, seed,
             generations, pop_size, profile):
    rng = np.random.default_rng(seed)
    sat, ap, ue = default_topology(num_sats, num_aps, num_ues, AREA_KM, rng)
    channel = generate_channel(num_sats, num_aps, num_ues, N_SAT_ANT,
                               P_AP_ANT, sat, ap, ue, PMAX, rng=rng)
    objective = make_objective("ee", RateModel(channel), PMAX)
    if algorithm == "GA":
        gene, fitness, _ = run_ga(objective, num_sats, num_aps, num_ues,
                                   generations, pop_size, rng=rng)
    elif algorithm == "HGA":
        gene, fitness, _ = run_hga(objective, num_sats, num_aps, num_ues,
                                    generations, pop_size, rng=rng)
    else:
        gene, fitness, _, _ = run_metade(
            objective, num_sats, num_aps, num_ues, generations, pop_size,
            reuse_theta=None, profile=profile, rng=rng)
    association, _ = decode(gene, num_sats, num_aps, num_ues, PMAX)
    sat = association[:, :num_sats].any(axis=1)
    ap = association[:, num_sats:].any(axis=1)
    counts = np.array([(~sat & ap).sum(), (sat & ~ap).sum(),
                       (sat & ap).sum(), (~sat & ~ap).sum()])
    return counts, float(fitness)


def run(scenarios=None, n_runs=20, generations=200, pop_size=20,
        profile="BALANCED_1TO2H_2026Q1", seed0=800, save=True):
    if scenarios is None:
        scenarios = [(10, 10, 1), (10, 20, 1), (20, 20, 1)]
    algorithms = ("GA", "HGA", "MetaDE")
    output = []
    for num_ues, num_aps, num_sats in scenarios:
        for algorithm in algorithms:
            samples = [_one_run(num_ues, num_aps, num_sats, algorithm,
                                seed0 + r, generations, pop_size, profile)
                       for r in range(n_runs)]
            counts = np.asarray([item[0] for item in samples])
            fitness = np.asarray([item[1] for item in samples])
            percentages = 100.0 * counts.mean(axis=0) / num_ues
            output.append({"K": num_ues, "M": num_aps, "S": num_sats,
                           "algorithm": algorithm,
                           "AP_only_percent": float(percentages[0]),
                           "SAT_only_percent": float(percentages[1]),
                           "Both_percent": float(percentages[2]),
                           "None_percent": float(percentages[3]),
                           "avg_ee": float(fitness.mean()),
                           "std_ee": float(fitness.std(ddof=1)) if n_runs > 1 else 0.0})
    if save:
        path = result_path("connection_distribution.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(output, handle, indent=2)
        print(f"  saved {path}")
    return output


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
