"""Demo_FullPipeline - paper-faithful MetaDE + transfer + per-instance guard,
validated on channel realizations never used before (seed base 3000).

    sources  5 realizations: fresh paper MetaDE -> theta library (built once)
    targets 20 realizations, every arm on the same target:
        fresh       paper MetaDE from scratch           (reference, ~365k calls)
        blind       one library theta, PDE 300 gen       (each of 5 -> 100 pairs)
        guard k=5   race all 5 for 30 gen, continue leader to 300
        guard k=3   same with every 3-subset of the library (10 per target)
        GA, HGA     at 6,020 calls (= blind) and 8,500 calls (= guard k=5)

Objectives: sumrate, ee, and the hard "no user left behind" versions
sumrate_minrate / ee_minrate (Func_MinRateConstrained, R_k >= 3 Mbps) and
sumrate_minrate45 (R_k >= 4.5 Mbps, the ITU-R M.2410 floor, R_MIN_ITU).

The guard configuration (k=5, probe=30) was chosen on the earlier seeds
(PROGRESS.md section 13); these targets are fresh, so this is its validation.

Run one objective per process:
    python3 -m metade.demo.Demo_FullPipeline sumrate
Writes results/full_pipeline_<objective>.{npz,json}.
"""

import json
import os
import sys
import time
from itertools import combinations

import numpy as np

from ..alg import run_ga, run_hga
from ..alg.Alg_MetaDE_Paper import paper_budget, run_metade_paper
from ..alg.Alg_PDE import run_pde
from ..functions import make_objective
from ..functions.Func_MinRateConstrained import R_MIN_ITU, ee_min_rate, sumrate_min_rate
from ..functions.objective_registry import per_user_rates
from .common import K, M, PMAX, result_path, S, build_channel

SEED_BASE = 3000
N_SOURCES, N_TARGETS = 5, 20
GENS, POP, PROBE = 300, 20, 30
PAPER_CFG = dict(meta_iters=20, meta_pop=12, base_iters=60, base_pop=20)
CONSTRAINED = {"sumrate_minrate": sumrate_min_rate, "ee_minrate": ee_min_rate,
               "sumrate_minrate45": lambda x, rm, p: sumrate_min_rate(x, rm, p, r_min=R_MIN_ITU)}


def objective(name, rm):
    if name in CONSTRAINED:
        fn = CONSTRAINED[name]
        return lambda x: fn(x, rm, PMAX)
    return make_objective(name, rm, PMAX)


def executor(f, theta, seed):
    dim = K * (S + M + 1)
    init = np.random.default_rng(seed).random((POP, dim))
    gene, _, conv = run_pde(f, dim, GENS, POP, theta,
                            rng=np.random.default_rng(seed + 1),
                            init_pop=init, jitter=0.0)
    return np.maximum.accumulate(conv), gene


def run(name):
    t0 = time.time()
    print(f"=== Full pipeline: {name} ===", flush=True)
    library = []
    for s in range(N_SOURCES):
        rm = build_channel(SEED_BASE + s)
        _, _, theta = run_metade_paper(objective(name, rm), S, M, K,
                                       rng=np.random.default_rng(SEED_BASE + 50 + s),
                                       **PAPER_CFG)
        library.append(theta)
        print(f"  library theta {s + 1}/{N_SOURCES}: {np.round(theta, 2)} "
              f"[{time.time() - t0:.0f}s]", flush=True)

    fresh = np.zeros(N_TARGETS)
    conv = np.zeros((N_SOURCES, N_TARGETS, GENS))
    ga = np.zeros((2, N_TARGETS, 2))        # [GA/HGA, target, at 6,020 / 8,500]
    min_rate = {k: np.zeros(N_TARGETS) for k in ("fresh", "guard5", "HGA_8500")}
    guard_gen = int(round((paper_guard_calls(5) / POP) - 1))
    for t in range(N_TARGETS):
        seed = SEED_BASE + 100 + t
        rm = build_channel(seed)
        f = objective(name, rm)
        g_fresh, fresh[t], _ = run_metade_paper(
            f, S, M, K, rng=np.random.default_rng(seed + 50), **PAPER_CFG)
        min_rate["fresh"][t] = per_user_rates(g_fresh, rm, PMAX).min()
        genes = []
        for s, theta in enumerate(library):
            conv[s, t], gene = executor(f, theta, seed + 7000)
            genes.append(gene)
        lead = int(np.argmax(conv[:, t, PROBE - 1]))
        min_rate["guard5"][t] = per_user_rates(genes[lead], rm, PMAX).min()
        for a, alg in enumerate((run_ga, run_hga)):
            g, _, c = alg(f, S, M, K, guard_gen, POP,
                          rng=np.random.default_rng(seed + 9000 + a))
            c = np.maximum.accumulate(c)
            ga[a, t] = c[GENS - 1], c[-1]
            if a == 1:
                min_rate["HGA_8500"][t] = per_user_rates(g, rm, PMAX).min()
        print(f"  target {t + 1}/{N_TARGETS}  fresh={fresh[t]:.4g}  "
              f"guard5={conv[lead, t, -1]:.4g}  HGA={ga[1, t, 1]:.4g} "
              f"[{time.time() - t0:.0f}s]", flush=True)

    final = conv[:, :, -1]
    arms = {"fresh (paper MetaDE)": (fresh, paper_budget(**PAPER_CFG))}
    arms["blind"] = (final.T.ravel(), POP * (GENS + 1))
    lead5 = np.argmax(conv[:, :, PROBE - 1], axis=0)
    arms["guard k=5 probe=30"] = (final[lead5, np.arange(N_TARGETS)], paper_guard_calls(5))
    g3 = []
    for t in range(N_TARGETS):
        for sub in combinations(range(N_SOURCES), 3):
            sub = list(sub)
            g3.append(final[sub[int(np.argmax(conv[sub, t, PROBE - 1]))], t])
    arms["guard k=3 probe=30"] = (np.array(g3), paper_guard_calls(3))
    arms["GA @6,020"] = (ga[0, :, 0], POP * (GENS + 1))
    arms["HGA @6,020"] = (ga[1, :, 0], POP * (GENS + 1))
    arms["GA @8,500"] = (ga[0, :, 1], paper_guard_calls(5))
    arms["HGA @8,500"] = (ga[1, :, 1], paper_guard_calls(5))

    reps = {"blind": N_SOURCES,
            "guard k=3 probe=30": len(list(combinations(range(N_SOURCES), 3)))}
    summary = {"library_one_time_calls": N_SOURCES * paper_budget(**PAPER_CFG),
               "min_user_rate": {k: float(v.min()) for k, v in min_rate.items()}}
    print(f"  {'arm':22s} {'mean':>7s} {'median':>7s} {'p90':>7s} {'worst':>7s}"
          f" {'>5%':>5s} {'feas':>5s} {'calls/run':>10s}")
    for arm, (vals, calls) in arms.items():
        ref = np.repeat(fresh, reps.get(arm, 1))
        feas = vals > 0
        # loss only where both the reference and the arm are feasible
        # (always true for the unconstrained objectives)
        both = feas & (ref > 0)
        loss = np.where(both, 100 * (ref - vals) / np.where(ref > 0, ref, 1), np.nan)
        lv = loss[both] if both.any() else np.array([np.nan])
        st = {"mean_loss": float(lv.mean()), "median_loss": float(np.median(lv)),
              "p90_loss": float(np.percentile(lv, 90)), "worst_loss": float(lv.max()),
              "frac_gt5": float((lv > 5).mean()), "feasible": float(feas.mean()),
              "mean_value": float(vals.mean()), "calls_per_run": int(calls)}
        summary[arm] = st
        print(f"  {arm:22s} {st['mean_loss']:7.2f} {st['median_loss']:7.2f}"
              f" {st['p90_loss']:7.2f} {st['worst_loss']:7.2f}"
              f" {100 * st['frac_gt5']:4.0f}% {100 * st['feasible']:4.0f}%"
              f" {calls:>10,}", flush=True)

    np.savez(result_path(f"full_pipeline_{name}.npz"), fresh=fresh,
             conv=conv, ga=ga, library=np.array(library),
             **{f"minrate_{k}": v for k, v in min_rate.items()})
    with open(result_path(f"full_pipeline_{name}.json"), "w",
              encoding="utf-8") as h:
        json.dump(summary, h, indent=2)
    print(f"  done [{time.time() - t0:.0f}s]")
    return summary


def paper_guard_calls(k):
    return k * POP * (PROBE + 1) + POP * (GENS - PROBE)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "sumrate")
