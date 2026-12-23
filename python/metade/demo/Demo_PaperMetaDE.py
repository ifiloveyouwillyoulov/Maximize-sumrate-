"""Demo_PaperMetaDE - paper-faithful MetaDE vs GA / HGA / thesis MetaDE at an
EQUAL budget of objective calls, the comparison used in arXiv:2502.10470v3
Table III. New file; no existing demo or result is changed.

Every arm returns the best solution it ever evaluated, and its anytime curve
is the best-so-far value against objective calls:

    GA, HGA          pop 20, generations stretched to the shared budget
    MetaDE (thesis)  run_metade fresh: Evolver -> theta*, then a Stage-2
                     Executor from scratch; only Stage-2 calls can produce
                     its answer, so its curve starts after the Evolver
    MetaDE (paper)   Alg_MetaDE_Paper: every executor call can produce the
                     answer, power-up in the final iteration

Run:  python3 -m metade.demo.Demo_PaperMetaDE [n_runs]
Writes results/paper_metade_{sumrate,ee}.npz, paper_metade.json and
paper_metade_{sumrate,ee}.png.
"""

import json
import os
import sys
import time

import numpy as np
import matplotlib.pyplot as plt

from ..alg import run_ga, run_hga, run_metade
from ..alg.Alg_MetaDE_Paper import paper_budget, run_metade_paper
from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, STYLE, build_channel
from .Plot_Convergence_FE import stage1_calls

SEED0 = {"sumrate": 100, "ee": 200}
NAMES = ("GA", "HGA", "MetaDE (thesis)", "MetaDE (paper)")
PAPER_CFG = dict(meta_iters=20, meta_pop=12, base_iters=60, base_pop=20)


class Recorder:
    """Wraps the objective; keeps every value so best-so-far can be read at
    any call count."""

    def __init__(self, f):
        self.f, self.values = f, []

    def __call__(self, x):
        v = self.f(x)
        self.values.append(v)
        return v

    def best_so_far(self, checkpoints, first_valid=0):
        v = np.asarray(self.values, dtype=float)
        v[:first_valid] = -np.inf
        run = np.maximum.accumulate(v)
        return np.array([run[min(c, len(run)) - 1] for c in checkpoints])


def run(objectives=("sumrate", "ee"), n_runs=10, pop_size=20):
    budget = paper_budget(**PAPER_CFG)
    ga_gens = budget // pop_size - 1
    s1 = stage1_calls()
    checkpoints = np.unique(np.round(np.logspace(np.log10(pop_size), np.log10(budget),
                                                 60)).astype(int))
    out = {}
    for obj in objectives:
        print(f"=== Equal-budget comparison: {obj}  ({n_runs} runs, "
              f"{budget:,} calls each) ===", flush=True)
        curves = {n: np.zeros((n_runs, checkpoints.size)) for n in NAMES}
        finals = {n: np.zeros(n_runs) for n in NAMES}
        calls = {n: 0 for n in NAMES}
        t0 = time.time()
        for r in range(n_runs):
            f = make_objective(obj, build_channel(SEED0[obj] + r), PMAX)
            rng = np.random.default_rng(SEED0[obj] + 5000 + r)
            arms = {
                "GA": (lambda g: run_ga(g, S, M, K, ga_gens, pop_size, rng=rng), 0),
                "HGA": (lambda g: run_hga(g, S, M, K, ga_gens, pop_size, rng=rng), 0),
                "MetaDE (thesis)": (lambda g: run_metade(g, S, M, K, 300, pop_size,
                                                         reuse_theta=None, rng=rng), s1),
                "MetaDE (paper)": (lambda g: run_metade_paper(g, S, M, K, rng=rng,
                                                              **PAPER_CFG), 0),
            }
            line = []
            for name, (call, first_valid) in arms.items():
                rec = Recorder(f)
                res = call(rec)
                calls[name] = len(rec.values)
                curves[name][r] = rec.best_so_far(checkpoints, first_valid)
                finals[name][r] = res[1]
                line.append(f"{name}={res[1]:.4g}")
            print(f"  run {r + 1}/{n_runs}  " + "  ".join(line)
                  + f"   [{time.time() - t0:.0f}s]", flush=True)

        ref = finals["HGA"]
        # per run target: 99.9 % of the best final any arm reached
        target = 0.999 * np.max([finals[n] for n in NAMES], axis=0)
        summary = {}
        for n in NAMES:
            d = 100 * (finals[n] - ref) / np.abs(ref)
            hit = curves[n] >= target[:, None]
            reach = np.where(hit.any(axis=1), checkpoints[hit.argmax(axis=1)], np.inf)
            summary[n] = {"mean_final": float(finals[n].mean()),
                          "calls": int(calls[n]),
                          "mean_gain_vs_HGA_pct": float(d.mean()),
                          "wins_vs_HGA": int((d > 0.01).sum()),
                          "losses_vs_HGA": int((d < -0.01).sum()),
                          "reached_target": int(np.isfinite(reach).sum()),
                          "median_calls_to_target": float(np.median(reach))}
            print(f"  {n:16s} mean={finals[n].mean():.5g}  calls={calls[n]:,}  "
                  f"vs HGA {d.mean():+.2f}% (win/loss {summary[n]['wins_vs_HGA']}/"
                  f"{summary[n]['losses_vs_HGA']})  reached 99.9% target "
                  f"{summary[n]['reached_target']}/{n_runs}, median calls "
                  f"{summary[n]['median_calls_to_target']:,.0f}")
        out[obj] = summary
        np.savez(result_path(f"paper_metade_{obj}.npz"),
                 checkpoints=checkpoints,
                 **{f"curve_{n}": curves[n] for n in NAMES},
                 **{f"final_{n}": finals[n] for n in NAMES})
        _plot(obj, checkpoints, curves)

    with open(result_path("paper_metade.json"), "w", encoding="utf-8") as h:
        json.dump(out, h, indent=2)
    return out


def _plot(obj, checkpoints, curves):
    style = {"GA": STYLE["GA"], "HGA": STYLE["HGA"],
             "MetaDE (thesis)": dict(color="red", linestyle=":", linewidth=2.0),
             "MetaDE (paper)": dict(color="red", linestyle="-", linewidth=2.2)}
    fig, ax = plt.subplots(figsize=(8.0, 5.2))
    for n, c in curves.items():
        y = np.where(np.isfinite(c), c, np.nan)
        ok = np.all(np.isfinite(y), axis=0)
        ax.plot(checkpoints[ok], y[:, ok].mean(axis=0), label=n, **style[n])
    ax.set_xscale("log")
    ax.set_xlabel("Objective-function calls (log scale)", fontsize=12)
    ax.set_ylabel("Best Sum Rate (Mbps)" if obj == "sumrate"
                  else "Best Fitness (Energy Efficiency)", fontsize=12)
    ax.set_title(f"Equal-Budget Comparison - {'Sum Rate' if obj == 'sumrate' else 'EE'}",
                 fontsize=13, fontweight="bold")
    ax.grid(True, which="both", alpha=0.25)
    ax.legend(loc="lower right", framealpha=0.95, fontsize=9)
    fig.tight_layout()
    path = result_path(f"paper_metade_{obj}.png")
    fig.savefig(path, dpi=160)
    plt.close(fig)
    print(f"  saved {path}")


if __name__ == "__main__":
    run(n_runs=int(sys.argv[1]) if len(sys.argv) > 1 else 10)
