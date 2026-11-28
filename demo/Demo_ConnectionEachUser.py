"""Per-user association and power analysis for an EE solution."""

import json
import os

import numpy as np

from ..alg import run_metade
from ..functions import decode, make_objective
from .common import K, M, PMAX, result_path, S, build_channel


def run(generations=200, pop_size=20, profile="BALANCED_1TO2H_2026Q1",
        seed=700, save=True):
    """Optimize one realization and return a JSON-friendly user table."""
    rm = build_channel(seed)
    objective = make_objective("ee", rm, PMAX)
    rng = np.random.default_rng(seed + 1000)
    gene, fitness, _, _ = run_metade(
        objective, S, M, K, generations, pop_size, reuse_theta=None,
        profile=profile, rng=rng)
    association, power = decode(gene, S, M, K, PMAX)
    stats = []
    for user in range(K):
        sat_count = int(association[user, :S].sum())
        ap_count = int(association[user, S:].sum())
        if sat_count and ap_count:
            kind = "Both (Sat+AP)"
        elif sat_count:
            kind = "Satellite Only"
        elif ap_count:
            kind = "AP Only"
        else:
            kind = "No Connection"
        stats.append({"user_id": user + 1, "num_satellites": sat_count,
                      "num_aps": ap_count, "power_w": float(power[user]),
                      "connection_type": kind})
    result = {"best_ee_bits_per_joule": float(fitness), "users": stats}
    if save:
        path = result_path("user_connection_details.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2)
        print(f"  saved {path}")
    return result


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
