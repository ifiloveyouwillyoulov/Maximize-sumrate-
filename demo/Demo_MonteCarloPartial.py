"""Demo_MonteCarloPartial - closed form vs Monte Carlo with PARTIAL association
(Thursday 26/11/2026).

Demo_MonteCarloClosedForm_Letter checks only full association, full power, 400 km².
The paper (main4.tex, Section 3.3) uses an arbitrary per-user association and
power dial on 15 km². This check draws, per channel, random switches
(satellite and every AP on with probability 1/2) and random power dials
eta ~ U(0, 1), on the 15 km² channels of Scenario_PaperArea (uma_r14 path loss),
and compares per-user rates under two Monte-Carlo receiver models:
    "all"        - every user reaches every receiver (physical);
    "associated" - a receiver is reached only by its associated users, the model of
                   GECCO '24 / TAES '25 that the closed form implements.

    python3 -m metade.demo.Demo_MonteCarloPartial
Writes results/01_model_validation/montecarlo_partial.md and .npz
"""

import math
import os
import time

import numpy as np

from ..functions import monte_carlo_rate
from ..scenario import Scenario_Grid as G0
from .common import PMAX, RESULTS, S

CASES = ((10, 10), (20, 20), (30, 24))
SEEDS = (8100, 8101, 8102)
N_SMALL = 3000


def run():
    G0.AREA_KM, G0.AP_PATHLOSS = math.sqrt(15.0), "uma_r14"
    rows, save = [], {}
    for M, K in CASES:
        for sd in SEEDS:
            rm = G0.build_channel(sd, M, K)
            rng = np.random.default_rng(sd + 555)
            A = (rng.random((K, S + M)) < 0.5).astype(float)
            p = rng.random(K) * PMAX
            cf = rm.rates(A, p)
            t0 = time.time()
            mca = monte_carlo_rate(A, p, rm.ch, n_small=N_SMALL,
                                   rng=np.random.default_rng(sd + 777), interference="associated")
            mcp = monte_carlo_rate(A, p, rm.ch, n_small=N_SMALL,
                                   rng=np.random.default_rng(sd + 777), interference="all")
            served = cf > 1e-6
            rel = np.abs(cf[served] - mca[served]) / np.maximum(mca[served], 1e-12) * 100
            ea = 100 * (cf.sum() - mca.sum()) / mca.sum()
            ep = 100 * (cf.sum() - mcp.sum()) / mcp.sum()
            rows.append((M, K, sd, A.mean(), served.sum(), cf.sum(), mca.sum(), ea,
                         np.median(rel), mcp.sum(), ep))
            save[f"M{M}_K{K}_s{sd}"] = np.vstack([cf, mca, mcp])
            print(f"{M}/{K} seed {sd}: CF {cf.sum():.2f} | MC assoc {mca.sum():.2f} ({ea:+.2f} %) | "
                  f"MC all {mcp.sum():.2f} ({ep:+.1f} %) ({time.time() - t0:.0f}s)", flush=True)
    folder = os.path.join(RESULTS, "01_model_validation")
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, "montecarlo_partial.npz"), **save)
    L = ["# Closed form vs Monte Carlo, partial association (Thursday 26/11/2026)", "",
         f"15 km², uma_r14, N = 100, W = 2. Random switches (each on with prob. 1/2) and power "
         f"dials eta ~ U(0,1); {N_SMALL} small-scale draws. Sum rates in Mbps; error = (CF - MC) / MC.",
         "MC assoc = a receiver is reached only by its associated users (model of GECCO '24 / TAES '25, "
         "what the closed form implements). MC all = every user reaches every receiver (physical).", "",
         "| M / K | seed | switches on | users served (CF) | CF | MC assoc | error % | per-user error median % | "
         "MC all | error % |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for M, K, sd, on, ns, a, b, e, med, c, ep in rows:
        L.append(f"| {M} / {K} | {sd} | {on:.2f} | {ns}/{K} | {a:.2f} | {b:.2f} | {e:+.2f} | {med:.2f} | "
                 f"{c:.2f} | {ep:+.1f} |")
    out = os.path.join(folder, "montecarlo_partial.md")
    with open(out, "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    run()
