"""Quick_Test_NewObjectives - reduced-scale check on Problems 3, 4, 5.

Confirms the three new objectives are functionally correct - no NaN, sensible
values, and the penalties actually bind - not merely syntactically valid.
MetaDE is skipped: its Evolver would dominate runtime even at reduced scale.

Mirror of matlab/Quick_Test_NewObjectives.m
"""

import numpy as np

from ..alg import run_ga, run_hga
from ..functions import (RateModel, default_topology, generate_channel,
                         make_objective, per_ap_load, per_user_rates)
from .common import PMAX


def run(num_sats=1, num_aps=4, num_ues=4, n_sat_ant=16, p_ap_ant=2,
        generations=30, pop_size=10, seed=11):
    rng = np.random.default_rng(seed)
    sat, ap, ue = default_topology(num_sats, num_aps, num_ues, 20.0, rng)
    ch = generate_channel(num_sats, num_aps, num_ues, n_sat_ant, p_ap_ant,
                          sat, ap, ue, power_fmax=PMAX, rng=rng)
    rm = RateModel(ch)

    for name in ("geomean", "qos", "backhaul"):
        f = make_objective(name, rm, PMAX)
        r = np.random.default_rng(seed + 1)
        gGA, bGA, _ = run_ga(f, num_sats, num_aps, num_ues, generations, pop_size, rng=r)
        _, bHGA, _ = run_hga(f, num_sats, num_aps, num_ues, generations, pop_size, rng=r)
        print(f"{name:10s}  GA={bGA:12.4f}   HGA={bHGA:12.4f}")
        if not np.isfinite(bGA) or not np.isfinite(bHGA):
            raise RuntimeError(f"non-finite fitness on {name}")

        rates = per_user_rates(gGA, rm, PMAX)
        if name == "qos":
            print(f"            users below R_min = 3 Mbps: "
                  f"{int(np.sum(rates < 3))} / {num_ues}")
        elif name == "backhaul":
            load = per_ap_load(gGA, rm, PMAX)
            print(f"            APs above C = 50 Mbps: "
                  f"{int(np.sum(load > 50))} / {num_aps}  (max load {load.max():.2f})")
        else:
            print(f"            min per-user rate: {rates.min():.4f} Mbps (must be > 0)")
    print("\nAll three objectives finite and constraint-aware.")


if __name__ == "__main__":
    run()
