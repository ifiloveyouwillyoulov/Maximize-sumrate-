"""Scenario_Admission_14_12 - admission control under full interference (Sunday 14/12/2026).

Future-work item 2. Every user reaches every receiver (interference "all"); objective
"admission45" (Func_Admission): first the number of users at >= 4.5 Mbps, then their sum rate.
Methods at the equal budget of 6,020 evaluations, on the 20 test channels (8100-8119) of main6:
    OPS-DE(main6 θ)  the setting OPS-DE selected for the main6 floor problem at this size under
                     full interference (results/17_full_interference/15_guard_variants), NOT
                     selected again for this objective: a transfer test
    DE               original DE/rand/1/bin, F 0.5, CR 0.9
    GA, HGA          as in main6
    L-SHADE          as in main6
    all-on           every link on, full power (one evaluation)
Same initial population for the DE family (seed + 7000) as in main6.
    cd python && OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_Admission_14_12 FAMILY M K
Writes results/17_full_interference/25_admission/<family>/S1_M<M>_K<K>.npz (common.RESULTS
switches to 17_full_interference when METADE_INTERFERENCE=all): per method n_ok (20), sum_ok (20), time (20).
"""
import os, sys, time
os.environ["METADE_INTERFERENCE"] = "all"
import numpy as np
from ..alg import run_ga, run_hga
from ..alg.Alg_LSHADE import run_lshade
from ..demo.common import PMAX, RESULTS, S
from ..functions import make_objective
from ..functions.build_rate_model import RateModel
from ..functions.Func_Admission import C_USER
from . import Scenario_Grid as G0, Scenario_GuardHoldout as GH, Scenario_GuardVariants as GV
from .Scenario_ClassicDE_09_12 import classic_de

OUT = os.path.join(RESULTS, "25_admission")
ARMS = ("OPS-DE(main6 θ)", "DE", "GA", "HGA", "L-SHADE", "all-on")


def run(fam, M, K):
    assert RateModel.INTERFERENCE == "all"
    GV.use_family(fam)
    pk = GH.picks(M, K)
    th = pk["pool"][pk["v1"]]
    dim = K * (M + 2)
    nt = len(G0.TARGET_SEEDS)
    R = {a: {"n_ok": np.zeros(nt), "sum_ok": np.zeros(nt), "time": np.zeros(nt)} for a in ARMS}
    for t, seed in enumerate(G0.TARGET_SEEDS):
        rm = G0.build_channel(seed, M, K)
        assert rm.interference == "all"
        f = make_objective("admission45", rm, PMAX)
        init = np.random.default_rng(seed + 7000).random((20, dim))
        jobs = {"OPS-DE(main6 θ)": lambda: G0.executor(f, th, seed + 7000, M, K)[0][-1],
                "DE": lambda: classic_de(f, init, np.random.default_rng(seed + 12000))[1],
                "GA": lambda: float(np.max(run_ga(f, S, M, K, 300, 20, rng=np.random.default_rng(seed + 9000))[2])),
                "HGA": lambda: float(np.max(run_hga(f, S, M, K, 300, 20, rng=np.random.default_rng(seed + 9001))[2])),
                "L-SHADE": lambda: run_lshade(f, init, 6020, np.random.default_rng(seed + 13000))[1],
                "all-on": lambda: f(np.ones(dim))}
        for a in ARMS:
            t0 = time.perf_counter()
            J = float(jobs[a]())
            R[a]["time"][t] = time.perf_counter() - t0
            R[a]["n_ok"][t] = np.floor(J / C_USER)
            R[a]["sum_ok"][t] = J - C_USER * R[a]["n_ok"][t]
    folder = os.path.join(OUT, fam)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, G0.scenario_name(M, K) + ".npz"),
             **{f"{a}|{k}": v for a, d in R.items() for k, v in d.items()})
    print("done", fam, M, K, {a: (float(np.mean(R[a]["n_ok"])), round(float(np.mean(R[a]["sum_ok"])))) for a in ARMS}, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
