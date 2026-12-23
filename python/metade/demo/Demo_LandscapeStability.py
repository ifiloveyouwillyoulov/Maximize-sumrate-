"""Demo_LandscapeStability - ground-truth cross-transfer fitness loss.

For each objective:
  1. per realization r, run the real Evolver -> theta*_r, SelfFitness(r)
  2. for every ordered pair i != j, apply theta*_i on realization j
  3. loss = 100*(Self(j) - transferred)/|Self(j)|, report the MEDIAN of the
     30 off-diagonal pairs

Self-fitness and transferred fitness are measured at the SAME production
budget. The old diagnostic run stopped the Executor at 10 generations, which
measures a convergence-SPEED penalty rather than a loss of final quality, and
is not comparable with the 0 % quoted for sum-rate.

Mirror of matlab/demo/Demo_LandscapeStability.m
"""

import json
import os
import time

import numpy as np

from ..alg import run_metade
from ..alg import TransferPolicy
from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, build_channel


def run(objectives=("sumrate", "qos", "ee", "geomean", "backhaul"),
        n_realizations=6, profile="BALANCED_1TO2H_2026Q1",
        generations=300, pop_size=20, seed0=500):
    print(f"=== Landscape stability  (N={n_realizations}, profile={profile}, "
          f"executor {pop_size}x{generations}) ===")
    summary = {}
    policy = TransferPolicy()
    for obj in objectives:
        print(f"\n--- {obj} ---")
        t0 = time.time()
        models = [build_channel(seed0 + r) for r in range(n_realizations)]
        funcs = [make_objective(obj, rm, PMAX) for rm in models]

        thetas, self_fit = [], np.zeros(n_realizations)
        for r in range(n_realizations):
            rng = np.random.default_rng(seed0 + 2000 + r)
            _, f, _, th = run_metade(funcs[r], S, M, K, generations, pop_size,
                                     reuse_theta=None, profile=profile, rng=rng)
            thetas.append(th)
            self_fit[r] = f
            print(f"  realization {r+1}/{n_realizations}: self-fitness = {f:.4f}"
                  f"   [{time.time()-t0:.0f}s]")

        loss = np.full((n_realizations, n_realizations), np.nan)
        for i in range(n_realizations):
            for j in range(n_realizations):
                if i == j:
                    continue
                rng = np.random.default_rng(seed0 + 3000 + 10 * i + j)
                _, f, _, _ = run_metade(funcs[j], S, M, K, generations,
                                        pop_size, reuse_theta=thetas[i], rng=rng)
                loss[i, j] = 100.0 * (self_fit[j] - f) / abs(self_fit[j])

        off = loss[~np.isnan(loss)]
        summary[obj] = dict(median=float(np.median(off)), mean=float(np.mean(off)),
                    p90=float(np.percentile(off, 90)),
                    realizations=n_realizations,
                    same_configuration=True,
                            seconds=time.time() - t0)
        summary[obj]["transfer_decision"] = policy.decide_from_summary(summary, obj)
        print(f"  median cross-transfer loss = {summary[obj]['median']:.2f} %"
              f"   (mean {summary[obj]['mean']:.2f} %, p90 {summary[obj]['p90']:.2f} %)")
        np.savez(result_path(f"landscape_{obj}.npz"),
                 loss=loss, self_fit=self_fit, thetas=np.array(thetas))

    print("\n=== median cross-transfer loss, production budget ===")
    for obj, s in sorted(summary.items(), key=lambda kv: kv[1]["median"]):
        print(f"  {obj:10s} {s['median']:7.2f} %")
    with open(result_path("landscape_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    return summary


if __name__ == "__main__":
    run()
