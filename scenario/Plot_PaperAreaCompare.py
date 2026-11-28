"""Plot_PaperAreaCompare - two comparison figures per (M, K) cell of results/14_paper_area,
in the BW figure style (docs/FIGURE_STYLE.md).

    1_sumrate_convergence  best sum-rate so far vs objective calls (0 .. 8,500) for guard, GA
               and HGA, mean over the 20 channels (a channel still below the floor counts its
               negative shortfall, about 0). The title gives how many channels meet the floor.
    2_cost     best so far vs objective calls (log), median over channels, as % of the fresh
               final value: fresh runs to 365,040 calls, the guard stops at 8,500 (big star).
               The title gives the call ratio and the guard's final % of fresh.

    python3 -m metade.scenario.Plot_PaperAreaCompare [floor45]
Writes results/14_paper_area/<obj>/figs_compare/<group>/M<MMM>_K<KKK>_{1_sumrate_convergence,2_cost}.png
for every finished cell (groups: nk_sweep, paper_cells, right_arm).
"""

import os
import sys

import numpy as np

from . import Scenario_Grid as G0
from . import Scenario_PaperArea as PA

GROUPS = {
    "nk_sweep": (PA.SWEEP_SUBDIR, [(n, n) for n in PA.SWEEP]),
    "paper_cells": (PA.SUBDIR, list(PA.SIZES)),
    "right_arm": (PA.SUBDIR, list(PA.RIGHT_ALL)),
}


def _data(obj, subdir, M, K):
    f = os.path.join(PA.ROOT, obj, subdir, G0.scenario_name(M, K), "data.npz")
    if not os.path.exists(f):
        return None
    d = dict(np.load(f))
    return d if d["done"].all() else None


def fig_sumrate(d, M, K, out):
    """Sum-rate convergence: best so far vs objective calls (0 .. 8,500), guard / GA / HGA,
    mean over the target channels. A channel that has not met the floor yet contributes its
    (negative) shortfall, i.e. about 0 - so the mean mixes feasibility and sum-rate."""
    import matplotlib.pyplot as plt
    from ..demo.Demo_SlideFigures import _frame, bw_plot

    nt = len(d["fresh"])
    grid = np.arange(G0.POP, G0.GUARD_CALLS + 1, G0.POP)          # one point per 20 calls
    ga_calls = G0.POP * (np.arange(G0.GA_GENS) + 2)                # column g: init + g+1 gens
    curves, final = {}, {}
    for arm in ("guard", "GA", "HGA"):
        Y = np.full((nt, grid.size), np.nan)
        for t in range(nt):
            if arm == "guard":
                c, v = G0.guard_trace(d["race"][t], d["lead"][t])
            else:
                c, v = ga_calls, np.maximum.accumulate(d["conv_" + arm][t])
            idx = np.searchsorted(c, grid, side="right") - 1
            ok = idx >= 0
            Y[t, ok] = v[idx[ok]]
        curves[arm] = np.nanmean(Y, axis=0)
        final[arm] = Y[:, -1]
    f, ax = plt.subplots(figsize=(7.5, 4.3))
    for arm in ("guard", "GA", "HGA"):
        bw_plot(ax, grid, curves[arm], arm)
    feas = ", ".join(f"{'Guard' if a == 'guard' else a} {(final[a] > 0).sum()}"
                     for a in ("guard", "GA", "HGA"))
    ax.set_title(f"1 satellite, {M} APs, {K} users, mean of {nt} channels\n"
                 f"channels meeting 4.5 Mbps at 8,500 calls: {feas}", fontsize=12)
    ax.set_xlabel("objective calls")
    ax.set_ylabel("best sum-rate so far (Mbps)")
    top = max(np.nanmax(v) for v in curves.values())
    ax.set_ylim(-0.04 * top, 1.06 * top)
    ax.set_xlim(0, G0.GUARD_CALLS * 1.01)
    ax.legend(loc="best", frameon=True)           # lower right covers GA/HGA in some cells
    _frame(ax)
    f.tight_layout(pad=1.2)
    f.savefig(out, dpi=220, facecolor="white")
    plt.close(f)


def fig_cost(d, M, K, out):
    import matplotlib.pyplot as plt
    from ..demo.Demo_SlideFigures import BW, _frame, bw_plot

    F = d["fresh"]
    use = np.nonzero(F > 0)[0]                      # % of fresh is defined only if fresh > 0
    grid = np.unique(np.round(np.geomspace(20, G0.FRESH_CALLS, 400)).astype(int))
    f, ax = plt.subplots(figsize=(7.5, 4.3))
    med = {}
    for arm, tr, stop in (("fresh", lambda t: G0.fresh_trace(d, t), G0.FRESH_CALLS),
                          ("guard", lambda t: G0.guard_trace(d["race"][t], d["lead"][t]),
                           G0.GUARD_CALLS)):
        rel = np.full((use.size, grid.size), np.nan)
        for r, t in enumerate(use):
            c, v = tr(t)
            idx = np.searchsorted(c, grid, side="right") - 1
            ok = (idx >= 0) & (grid <= stop)
            rel[r, ok] = 100 * v[idx[ok]] / F[t]
        med[arm] = np.nanmedian(np.where(np.isnan(rel), np.nan, rel), axis=0) \
            if use.size else np.full(grid.size, np.nan)
        bw_plot(ax, grid, med[arm], arm, logx=True)
    i = np.arange(len(F))
    G = d["race"][i, d["lead"], -1]
    g_final = float(np.median(100 * G[use] / F[use])) if use.size else np.nan
    ax.plot(G0.GUARD_CALLS, g_final, "*", color=BW["guard"]["color"], ms=20, zorder=5)
    lo = np.nanmin([g_final, np.nanmin(med["fresh"][grid >= G0.GUARD_CALLS])])
    ax.set_ylim(max(lo - 6, -50), 106)
    ax.set_xscale("log")
    ratio = G0.FRESH_CALLS / G0.GUARD_CALLS
    ax.set_title(f"1 satellite, {M} APs, {K} users — guard {G0.GUARD_CALLS:,} vs fresh "
                 f"{G0.FRESH_CALLS:,} calls ({ratio:.0f}× fewer)\n"
                 f"guard final = {g_final:.1f} % of fresh final (median, {use.size} channels "
                 f"where fresh meets 4.5 Mbps)", fontsize=11)
    ax.set_xlabel("objective calls (log)")
    ax.set_ylabel("best so far, % of fresh final (median)")
    ax.legend(loc="lower right", frameon=True)
    _frame(ax)
    f.tight_layout(pad=1.2)
    f.savefig(out, dpi=220, facecolor="white")
    plt.close(f)
    return g_final


def run(obj="floor45"):
    PA._select(obj)                                  # area, path loss
    for group, (subdir, cells) in GROUPS.items():
        folder = os.path.join(PA.ROOT, obj, "figs_compare", group)
        os.makedirs(folder, exist_ok=True)
        for M, K in cells:
            d = _data(obj, subdir, M, K)
            if d is None:
                continue
            stem = os.path.join(folder, f"M{M:03d}_K{K:03d}")
            fig_sumrate(d, M, K, stem + "_1_sumrate_convergence.png")
            g = fig_cost(d, M, K, stem + "_2_cost.png")
            print(f"wrote {stem}_{{1_sumrate_convergence,2_cost}}.png  guard final {g:.1f} % of fresh")


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "floor45")
