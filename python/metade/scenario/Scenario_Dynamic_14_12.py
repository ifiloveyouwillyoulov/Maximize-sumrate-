"""Scenario_Dynamic_14_12 - channels that change over time; warm start (Sunday 14/12/2026).

Future-work item 5. A channel of main6 (seed s) is followed for FRAMES frames of DT seconds:
the satellite moves along x at 7.6 km/s and is at its main6 position in mid-pass
(frames 0-9 span 4.5 min, about one LEO pass), every user moves in a fixed random direction at a
random speed in [0, 15] m/s (pedestrians to cars), APs stay. The random draws of the channel
generator (shadowing, beam phase) use the same seed in every frame, so consecutive frames are
correlated. Every method uses the OPS-DE setting of main6 for this size:
    cold-300   random initial population, 300 generations (6,020 evaluations), every frame
    warm-100   initial population = final population of the previous frame, 100 generations
               (2,020 evaluations); frame 0 uses the cold-300 run
    warm-300   as warm-100 with 300 generations
    reuse      the best solution of the previous frame's cold-300 run, evaluated on the new
               channel (1 evaluation, no optimisation)
    GA         GA of main6, 300 generations, every frame (reference)
    cd python && OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_Dynamic_14_12 FAMILY M K
Writes results/27_dynamic/<family>/S1_M<M>_K<K>.npz: <method> -> (trajectories x frames) scores.
"""
import os, sys
import numpy as np
from ..alg import run_ga
from ..alg.Alg_PDE import run_pde
from ..demo.common import N_SAT_ANT, P_AP_ANT, PMAX, RESULTS, S
from ..functions import RateModel, default_topology, generate_channel, make_objective
from . import Scenario_Grid as G0, Scenario_GuardHoldout as GH, Scenario_GuardVariants as GV

OUT = os.path.join(RESULTS, "27_dynamic")
FRAMES, DT, V_SAT, V_UE_MAX = 10, 30.0, 7.6e3, 15.0
TRAJ = 5
ARMS = ("cold-300", "warm-100", "warm-300", "reuse", "GA")


def frame_channel(seed, M, K, frame):
    sat, _, _ = default_topology(S, M, K, G0.AREA_KM, np.random.default_rng(0))
    half = G0.AREA_KM * 1e3 / 2.0
    ap = np.random.default_rng(seed).uniform(-half, half, size=(M, 2))
    ue = np.random.default_rng(seed + 1).uniform(-half, half, size=(K, 2))
    mv = np.random.default_rng(seed + 3)
    ang, spd = mv.uniform(0, 2 * np.pi, K), mv.uniform(0, V_UE_MAX, K)
    t = frame * DT
    ue = ue + t * spd[:, None] * np.column_stack([np.cos(ang), np.sin(ang)])
    sat = sat.copy()
    sat[:, 0] += V_SAT * (t - (FRAMES - 1) * DT / 2)   # pass: main6 position at mid-pass
    ch = generate_channel(S, M, K, N_SAT_ANT, P_AP_ANT, sat, ap, ue, power_fmax=PMAX,
                          rng=np.random.default_rng(seed + 2), ap_pathloss=G0.AP_PATHLOSS)
    return RateModel(ch)


def run(fam, M, K):
    GV.use_family(fam)
    pk = GH.picks(M, K)
    th = pk["pool"][pk["v1"]]
    dim = K * (M + 2)
    R = {a: np.zeros((TRAJ, FRAMES)) for a in ARMS}
    for j, seed in enumerate(G0.TARGET_SEEDS[:TRAJ]):
        prev_best, pops = None, {}
        for fr in range(FRAMES):
            f = make_objective(GV.OBJ_NAME, frame_channel(seed, M, K, fr), PMAX)
            rs = seed + 7000 + 101 * fr
            cold = run_pde(f, dim, 300, 20, th, rng=np.random.default_rng(rs + 1),
                           init_pop=np.random.default_rng(rs).random((20, dim)), jitter=0.0,
                           return_population=True)
            R["cold-300"][j, fr] = cold[1]
            for a, gens in (("warm-100", 100), ("warm-300", 300)):
                if fr == 0:
                    R[a][j, fr], pops[a] = cold[1], cold[3]
                    continue
                out = run_pde(f, dim, gens, 20, th, rng=np.random.default_rng(rs + 2),
                              init_pop=pops[a], jitter=0.0, return_population=True)
                R[a][j, fr], pops[a] = out[1], out[3]
            R["reuse"][j, fr] = cold[1] if fr == 0 else f(prev_best)
            prev_best = cold[0]                       # best of this frame's cold-300 run
            R["GA"][j, fr] = float(np.max(run_ga(f, S, M, K, 300, 20, rng=np.random.default_rng(rs + 9000))[2]))
        print(f"  traj {j + 1}/{TRAJ}", flush=True)
    folder = os.path.join(OUT, fam)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, G0.scenario_name(M, K) + ".npz"), **R)
    print("done", fam, M, K, {a: round(float(R[a][:, 1:].mean()), 1) for a in ARMS}, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
