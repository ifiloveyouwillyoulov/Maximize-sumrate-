"""Scenario_DynamicMix_14_12 - remedy for the failed warm start of Scenario_Dynamic_14_12 (Thứ Hai 14/12/2026).

Plain warm start fails: after one 30 s frame the old best breaks the floor and the old
population has converged (mean std 0.08-0.09 per gene vs 0.29 for a random one), so DE barely
moves. Remedy tested here, same channels and OPS-DE setting as Scenario_Dynamic_14_12:
    cold-100   random initial population, 100 generations (2,020 evaluations), every frame
    mix-100    initial population = 2 best of the previous frame's mix-100 population
               + 18 random (same random draws as cold-100), 100 generations
    cold-100 and mix-100 use the same random numbers, so pairs differ only by the 2 kept solutions.
    cd python && OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_DynamicMix_14_12 FAMILY M K
Writes results/27_dynamic/<family>/S1_M<M>_K<K>_mix.npz: arm -> (trajectories x frames) scores.
"""
import os, sys
import numpy as np
from ..alg.Alg_PDE import run_pde
from ..demo.common import PMAX
from ..functions import make_objective
from . import Scenario_Grid as G0, Scenario_GuardHoldout as GH, Scenario_GuardVariants as GV
from .Scenario_Dynamic_14_12 import FRAMES, OUT, TRAJ, frame_channel

KEEP = 2


def run(fam, M, K):
    GV.use_family(fam)
    pk = GH.picks(M, K)
    th = pk["pool"][pk["v1"]]
    dim = K * (M + 2)
    R = {a: np.zeros((TRAJ, FRAMES)) for a in ("cold-100", "mix-100")}
    for j, seed in enumerate(G0.TARGET_SEEDS[:TRAJ]):
        keep = None
        for fr in range(FRAMES):
            f = make_objective(GV.OBJ_NAME, frame_channel(seed, M, K, fr), PMAX)
            rs = seed + 7000 + 101 * fr
            init = np.random.default_rng(rs).random((20, dim))
            c = run_pde(f, dim, 100, 20, th, rng=np.random.default_rng(rs + 1), init_pop=init, jitter=0.0)
            R["cold-100"][j, fr] = c[1]
            mix = init.copy()
            if keep is not None:
                mix[:KEEP] = keep
            out = run_pde(f, dim, 100, 20, th, rng=np.random.default_rng(rs + 1), init_pop=mix,
                          jitter=0.0, return_population=True)
            R["mix-100"][j, fr] = out[1]
            keep = out[3][np.argsort(-out[4])[:KEEP]].copy()
        print(f"  traj {j + 1}/{TRAJ}", flush=True)
    folder = os.path.join(OUT, fam)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, G0.scenario_name(M, K) + "_mix.npz"), **R)
    print("done", fam, M, K, {a: round(float(R[a][:, 1:].mean()), 1) for a in R}, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
