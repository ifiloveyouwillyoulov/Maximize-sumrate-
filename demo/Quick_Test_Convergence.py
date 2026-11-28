"""Quick_Test_Convergence - reduced-scale sanity check on Problems 1 and 2.

Runs in seconds. Use it to verify nothing is broken before launching anything
expensive. Mirror of matlab/Quick_Test_Convergence.m
"""

import numpy as np

from ..alg import run_ga, run_hga, run_metade_fresh
from ..functions import (RateModel, default_topology, generate_channel,
                         make_objective)
from .common import PMAX


def run(num_sats=1, num_aps=4, num_ues=4, n_sat_ant=16, p_ap_ant=2,
        generations=30, pop_size=10, seed=7):
    rng = np.random.default_rng(seed)
    sat, ap, ue = default_topology(num_sats, num_aps, num_ues, 20.0, rng)
    ch = generate_channel(num_sats, num_aps, num_ues, n_sat_ant, p_ap_ant,
                          sat, ap, ue, power_fmax=PMAX, rng=rng)
    rm = RateModel(ch)

    ok = True
    for name in ("sumrate", "ee"):
        f = make_objective(name, rm, PMAX)
        r = np.random.default_rng(seed + 1)
        _, bGA, _ = run_ga(f, num_sats, num_aps, num_ues, generations, pop_size, rng=r)
        _, bHGA, _ = run_hga(f, num_sats, num_aps, num_ues, generations, pop_size, rng=r)
        _, bMDE, _, _ = run_metade_fresh(f, num_sats, num_aps, num_ues,
                                         generations, pop_size,
                                         profile="DIAGNOSTIC", rng=r)
        print(f"{name:8s}  GA={bGA:12.4f}   HGA={bHGA:12.4f}   MetaDE={bMDE:12.4f}")
        ok &= all(np.isfinite([bGA, bHGA, bMDE]))
    if not ok:
        raise RuntimeError("Quick_Test_Convergence: non-finite fitness")
    print("\nAll finite, no crash. Safe to launch the full demos.")


if __name__ == "__main__":
    run()
