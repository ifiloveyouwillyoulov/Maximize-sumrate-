"""Demo_Convergence_Rate_Guard - Demo_Convergence_Rate with MetaDE replaced by
guarded transfer (k = 5).

Same channels (seeds 100..119), same GA/HGA seeds and call order as
Demo_Convergence_Rate, so the GA/HGA curves are identical to
convergence_sumrate.npz and only the third arm differs:

    guard k=5   the 5 library theta (paper MetaDE, source channels
                3000..3004, read from equal_channels_sumrate.npz) are raced for
                PROBE generations; the leader is continued to 300
                ->  8,500 calls per channel, no Evolver run on any target

Its curve is the leader's per-generation best, as in
Demo_ConvergenceEqualChannels. GA/HGA use 6,020 calls per channel; the guard's
extra 2,480 race calls are not on the generation axis.

    python3 -m metade.demo.Demo_Convergence_Rate_Guard      (~1 min)

Writes convergence_sumrate_guard5.{npz,png}.
"""

import json
import os
import time

import numpy as np

from ..alg import run_ga, run_hga
from ..functions import make_objective
from .common import (K, M, PMAX, result_path, S, STYLE, build_channel,
                     plot_convergence, report_convergence)
from .Demo_FullPipeline import GENS, PROBE, executor, paper_guard_calls

GUARD = "Guard k=5"
STYLE.setdefault(GUARD, STYLE["MetaDE"])


def run(n_runs=20, generations=GENS, pop_size=20, seed0=100):
    library = np.load(result_path("equal_channels_sumrate.npz"))["library"]
    print(f"=== Convergence - sum-rate  ({n_runs} runs x {generations} gen, "
          f"guard k={len(library)}, probe {PROBE}) ===")
    names = ("GA", "HGA", GUARD)
    conv = {n: np.zeros((n_runs, generations)) for n in names}
    best = {n: np.zeros(n_runs) for n in names}
    leader = np.zeros(n_runs, dtype=int)

    t0 = time.time()
    for r in range(n_runs):
        seed = seed0 + r
        f = make_objective("sumrate", build_channel(seed), PMAX)
        rng = np.random.default_rng(seed0 + 1000 + r)

        _, b, c = run_ga(f, S, M, K, generations, pop_size, rng=rng)
        conv["GA"][r], best["GA"][r] = c, b
        _, b, c = run_hga(f, S, M, K, generations, pop_size, rng=rng)
        conv["HGA"][r], best["HGA"][r] = c, b

        curves = np.stack([executor(f, th, seed + 7000)[0] for th in library])
        leader[r] = int(np.argmax(curves[:, PROBE - 1]))
        conv[GUARD][r] = curves[leader[r]]
        best[GUARD][r] = curves[leader[r], -1]
        print(f"  run {r+1:2d}/{n_runs}  GA={best['GA'][r]:9.3f}  "
              f"HGA={best['HGA'][r]:9.3f}  guard={best[GUARD][r]:9.3f} "
              f"(theta {leader[r] + 1})   [{time.time()-t0:.0f}s]")

    calls = {"GA": pop_size * (generations + 1),
             "HGA": pop_size * (generations + 1),
             GUARD: paper_guard_calls(len(library))}
    mean = {n: conv[n].mean(axis=0) for n in names}
    np.savez(result_path("convergence_sumrate_guard5.npz"),
             conv_GA=conv["GA"], conv_HGA=conv["HGA"], conv_guard=conv[GUARD],
             best_GA=best["GA"], best_HGA=best["HGA"], best_guard=best[GUARD],
             leader=leader, library=library, calls=json.dumps(calls))
    plot_convergence(mean, "Best Sum Rate (Mbps)",
                     "Convergence of Algorithms - Sum Rate (Guard k=5)",
                     "convergence_sumrate_guard5.png")
    report_convergence(mean)
    print("  objective calls per channel: " +
          "  ".join(f"{n}={c:,}" for n, c in calls.items()))
    return mean


if __name__ == "__main__":
    run()
