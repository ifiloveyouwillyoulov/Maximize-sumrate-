"""Scenario_MetaDEPH_14_12 - MetaDE with a progressive horizon vs full MetaDE (Sunday 14/12/2026).

Future-work item 4. MetaDE-PH (Alg_MetaDE_PH, 364,800 calls) on the 20 test channels of main6,
with the same rng seed (seed + 50) as the stored full MetaDE run ("fresh", 365,040 calls), so
both start from the same one-shot population. Paired with the stored fresh / OPS-DE / GA / HGA.
    cd python && OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_MetaDEPH_14_12 FAMILY M K
Writes results/26_metade_ph/<family>/S1_M<M>_K<K>.npz: ph (20), theta (20 x 6), time (20).
"""
import os, sys, time
import numpy as np
from ..alg.Alg_MetaDE_PH import run_metade_ph
from ..demo.common import PMAX, RESULTS, S
from ..functions import make_objective
from . import Scenario_Grid as G0, Scenario_GuardHoldout as GH, Scenario_GuardVariants as GV

OUT = os.path.join(RESULTS, "26_metade_ph")


def run(fam, M, K):
    GV.use_family(fam)
    GH.picks(M, K)
    nt = len(G0.TARGET_SEEDS)
    ph, th, tm = np.zeros(nt), np.zeros((nt, 6)), np.zeros(nt)
    for t, seed in enumerate(G0.TARGET_SEEDS):
        f = make_objective(GV.OBJ_NAME, G0.build_channel(seed, M, K), PMAX)
        t0 = time.perf_counter()
        _, ph[t], th[t] = run_metade_ph(f, S, M, K, rng=np.random.default_rng(seed + 50))
        tm[t] = time.perf_counter() - t0
    folder = os.path.join(OUT, fam)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, G0.scenario_name(M, K) + ".npz"), ph=ph, theta=th, time=tm)
    print("done", fam, M, K, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
