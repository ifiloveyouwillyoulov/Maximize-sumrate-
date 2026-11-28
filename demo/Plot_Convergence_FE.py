"""Plot_Convergence_FE - re-plot the stored convergence runs against cumulative
objective calls (FE) instead of generations, so the Evolver's cost is visible.

No new optimisation runs: reads convergence_{sumrate,ee}.npz.

FE counts are exact (counted by wrapping the objective), including the initial
population evaluation at both levels:
    GA / HGA / Executor   pop * (gen + 1)
    Evolver (Stage 1)     meta_pop * (meta_iters + 1) * pop * (base_iters + 1)
For BALANCED_1TO2H_2026Q1 the Evolver costs 366,000 calls (PROGRESS.md quotes
345,600, which omits the two initial-population evaluations).

    sum-rate: transfer ON -> one Evolver run shared by n_runs runs,
              charged as stage1 / n_runs per run (amortised)
    EE:       transfer OFF -> every run pays the full Evolver cost
"""

import os

import numpy as np
import matplotlib.pyplot as plt

from ..alg import evaluation_budget
from .common import result_path, STYLE


def stage1_calls(profile="BALANCED_1TO2H_2026Q1", pop_size=20):
    return evaluation_budget(profile, pop_size=pop_size)["stage1"]


def fe_axis(generations, pop_size, offset=0):
    """Cumulative calls after each generation g = 1..generations."""
    return offset + pop_size * (np.arange(1, generations + 1) + 1)


def calls_to_target(fe, curve, target):
    hit = np.nonzero(curve >= target)[0]
    return int(fe[hit[0]]) if hit.size else None


def _plot(objective, ylabel, title, filename, transfer, pop_size=20,
          profile="BALANCED_1TO2H_2026Q1"):
    d = np.load(result_path(f"convergence_{objective}.npz"))
    curves = {n: d[f"conv_{n}"].mean(axis=0) for n in ("GA", "HGA", "MetaDE")}
    n_runs, G = d["conv_GA"].shape
    s1 = stage1_calls(profile, pop_size)
    meta_offset = s1 / n_runs if transfer else s1
    fes = {"GA": fe_axis(G, pop_size), "HGA": fe_axis(G, pop_size),
           "MetaDE": fe_axis(G, pop_size, meta_offset)}
    label = {"GA": "GA", "HGA": "HGA",
             "MetaDE": (f"MetaDE (transfer ON, Evolver shared by {n_runs} runs)"
                        if transfer else "MetaDE (transfer OFF, Evolver every run)")}

    fig, ax = plt.subplots(figsize=(8.0, 5.2))
    for n in ("GA", "HGA", "MetaDE"):
        ax.plot(fes[n], curves[n], label=label[n], **STYLE[n])
    ymin, ymax = ax.get_ylim()
    marks = [(meta_offset, f"Evolver / run\n{meta_offset:,.0f}")]
    if transfer:
        marks.append((s1, f"without transfer\n{s1:,.0f}"))
    for x, text in marks:
        ax.axvline(x, color="0.55", linestyle=":", linewidth=1.2)
        ax.text(x * 0.92, ymax - 0.03 * (ymax - ymin), text,
                ha="right", va="top", fontsize=9, color="0.3")
    ax.set_xscale("log")
    ax.set_xlim(right=s1 * 1.6)
    ax.set_xlabel("Objective-function calls per run (log scale)", fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.grid(True, which="both", alpha=0.25)
    ax.legend(loc="lower right", framealpha=0.95, fontsize=9)
    fig.tight_layout()
    path = result_path(filename)
    fig.savefig(path, dpi=160)
    plt.close(fig)
    print(f"  saved {path}")

    # fixed-target table: calls needed to reach 99% of the best final mean
    target = 0.99 * max(c[-1] for c in curves.values())
    print(f"  {objective}: target = 99% of best final mean = {target:.4g}")
    for n in ("GA", "HGA", "MetaDE"):
        hit = calls_to_target(fes[n], curves[n], target)
        print(f"    {n:6s} final={curves[n][-1]:.4g}  total calls/run="
              f"{fes[n][-1]:>9,.0f}  calls to target="
              f"{'not reached' if hit is None else f'{hit:,}'}")
    return curves, fes


def run():
    print(f"=== Convergence vs objective calls (Evolver = {stage1_calls():,} calls) ===")
    _plot("sumrate", "Best Sum Rate (Mbps)",
          "Sum Rate vs Objective Calls", "convergence_sumrate_fe.png",
          transfer=True)
    _plot("ee", "Best Fitness (Energy Efficiency)",
          "Energy Efficiency vs Objective Calls", "convergence_ee_fe.png",
          transfer=False)


if __name__ == "__main__":
    run()
