"""hmt_minimal - HMT (Horizon-Matched Transfer, called "guard V1" in the logs) end to end
on ONE network size, in one readable file (Saturday 28/11/2026).

Problem: scenario S1 of main5.tex - 1 LEO satellite (100 antennas), M APs x 2 antennas,
K users on 15 km^2, objective = sum rate with a hard 4.5 Mbps floor per user
(feasibility-first score J, Eq. (score) of the paper).

    python3 -m metade.examples.hmt_minimal 10 10            # full budget, reproduces PROGRESS §32-§33
    python3 -m metade.examples.hmt_minimal 10 10 --quick    # tiny MetaDE budget, ~1 min, smoke test

Steps (Algorithm 1 of main5.tex):
  OFFLINE (once per size)
    1. fresh MetaDE (paper version, Alg_MetaDE_Paper) on the 5 source channels 8000-8004
       -> library L = {theta*_1 .. theta*_5}                       5 x 365,040 calls
    2. score every theta in L on every source: one plain DE (PDE) run of G = 300 generations,
       all theta sharing the initial population of that source (seed = source seed + 7000)
                                                                   25 x 6,020 calls
    3. rank the 5 theta per source (1 = best, ties averaged), keep the theta with the smallest
       mean rank; ties -> larger mean score                        -> theta_hat
  ONLINE (every new channel)
    4. one PDE run with theta_hat for 300 generations              6,020 calls
       (compared here with GA at 8,500 calls on the same channels)

With the full budget, steps 1-3 reproduce the stored library and pick of
results/15_guard_variants (asserted when those files are present).
"""

import math
import os
import sys
import time

import numpy as np
from scipy.stats import rankdata

from ..alg import run_ga
from ..alg.Alg_MetaDE_Paper import run_metade_paper
from ..demo.common import PMAX, S
from ..demo.Demo_FullPipeline import PAPER_CFG
from ..functions import make_objective, per_user_rates
from ..scenario import Scenario_Grid as G0

OBJECTIVE = "sumrate_minrate45"          # sum rate, hard floor 4.5 Mbps, feasibility-first
SOURCES = range(8000, 8005)
NEW = range(8200, 8205)                  # 5 of the 20 "new" channels of the paper
QUICK_CFG = dict(PAPER_CFG, meta_iters=3, base_iters=10)


def setup_scenario_s1():
    G0.AREA_KM = math.sqrt(15.0)         # 15 km^2 square
    G0.AP_PATHLOSS = "uma_r14"           # 3GPP UMa ground path loss


def objective(seed, M, K):
    rm = G0.build_channel(seed, M, K)    # channel realisation = problem instance
    return make_objective(OBJECTIVE, rm, PMAX), rm


def offline(M, K, cfg):
    t0 = time.time()
    library = []
    for s in SOURCES:                                                     # step 1
        f, _ = objective(s, M, K)
        _, _, theta = run_metade_paper(f, S, M, K, rng=np.random.default_rng(s + 50), **cfg)
        library.append(theta)
        print(f"  MetaDE on source {s}: theta* = {np.round(theta, 3)}  [{time.time() - t0:.0f}s]")
    library = np.array(library)
    V = np.empty((len(library), len(SOURCES)))                            # step 2
    for j, s in enumerate(SOURCES):
        f, _ = objective(s, M, K)
        for i, th in enumerate(library):
            V[i, j] = G0.executor(f, th, s + 7000, M, K)[0][-1]
    R = np.column_stack([rankdata(-V[:, j]) for j in range(V.shape[1])])  # step 3
    pick = int(np.lexsort((-V.mean(1), R.mean(1)))[0])
    print(f"  scores at G = 300 (rows = theta, cols = sources):\n{np.round(V, 1)}")
    print(f"  mean ranks {R.mean(1)} -> theta_hat = library[{pick}] = {np.round(library[pick], 3)}")
    return library, pick


def online(theta, M, K):
    rows = []
    for s in NEW:                                                         # step 4
        f, rm = objective(s, M, K)
        conv, gene = G0.executor(f, theta, s + 7000, M, K)
        r = per_user_rates(gene, rm, PMAX)
        _, ga_fit, _ = run_ga(f, S, M, K, G0.GA_GENS, G0.POP, rng=np.random.default_rng(s + 9000))
        rows.append((s, conv[-1], r.min(), ga_fit))
        print(f"  channel {s}: HMT J = {conv[-1]:9.1f} (worst user {r.min():5.2f} Mbps)   "
              f"GA J = {ga_fit:9.1f}")
    return rows


def check_against_stored(M, K, library, pick):
    from ..scenario import Scenario_GuardHoldout as GH
    from ..scenario import Scenario_GuardVariants as GV
    GV.use_family("floor45")
    try:
        pk = GH.picks(M, K)
    except (OSError, KeyError):
        print("  (stored results not found; skipping the reproduction check)")
        return
    assert np.allclose(library, pk["d"]["library"]), "library differs from results/14_paper_area"
    assert pick == pk["v1"], "theta_hat differs from results/15_guard_variants"
    print("  reproduction check passed: same library and same theta_hat as the paper results")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    M, K = (int(args[0]), int(args[1])) if len(args) == 2 else (10, 10)
    quick = "--quick" in sys.argv
    setup_scenario_s1()
    print(f"HMT on M = {M} APs, K = {K} users, 15 km^2, floor 4.5 Mbps"
          f"{' (QUICK budget, not the paper setting)' if quick else ''}")
    print("OFFLINE")
    library, pick = offline(M, K, QUICK_CFG if quick else PAPER_CFG)
    if not quick:
        check_against_stored(M, K, library, pick)
    print("ONLINE (6,020 calls per channel; GA uses 8,500)")
    online(library[pick], M, K)


if __name__ == "__main__":
    main()
