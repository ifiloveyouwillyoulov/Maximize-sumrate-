"""Plot_GuardVariants - sum-rate convergence of the guard variants V1, V2, V4 (PROGRESS §33)
against GA, HGA and the old guard V0, one figure per (M, K), BW figure style
(docs/FIGURE_STYLE.md).

x = objective calls on the target channel (0 .. 9,040), y = best sum-rate so far, mean over the
20 target channels of the cell (seeds 8100-8119; the new holdout channels have no GA/HGA curves).
For the floor-45 family a channel still below the floor contributes its negative shortfall
(about 0), as in Plot_PaperAreaCompare. Fresh MetaDE (365,040 calls) is the dashed reference line
at its final mean value.

Call accounting per channel:
    V1, V2   one θ, 300 generations: 20 (init) + 20 per generation -> 6,020
    V4       top 2 θ side by side to generation 150, the better one alone to 300 -> 9,040
             (best value seen by either branch, B4)
    V0       race of 5 θ for 30 generations, leader alone to 300 -> 8,500 (Scenario_Grid.guard_trace)
    GA, HGA  20 per generation, 424 generations -> 8,500

    python3 -m metade.scenario.Plot_GuardVariants [floor45|users400|all]
Writes results/15_guard_variants/<family folder>/figs_convergence/M<MMM>_K<KKK>_sumrate_convergence.png
(all arms + fresh reference) and figs_convergence_3arms/<V1|V2|V4>/M<MMM>_K<KKK>_GA_HGA_<V>.png
(three lines only: GA, HGA and that variant; added 25/11/2026).
"""

import os
import sys

import numpy as np

from . import Scenario_Grid as G0
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV

POP, GENS, PROBE = G0.POP, 300, G0.PROBE
HALF = 150                                         # V4 decision generation


def traces(M, K):
    """(calls, mean best-so-far) per arm over the cell's 20 target channels, plus extras."""
    pk = GH.picks(M, K)
    d, v = pk["d"], pk["v"]
    i = np.arange(GENS)
    one = POP * (i + 2)
    tgt = v["tgt_idx"].tolist()
    cur = lambda c: v["tgt_curves"][tgt.index(c)]                  # (20, 300), best so far
    v1 = d["race"][:, pk["v1"], :]
    a, b = cur(pk["v2"][0]), cur(pk["v2"][1])
    v4_calls = np.where(i < HALF, 2 * POP * (i + 2), 2 * POP * (HALF + 1) + POP * (i - HALF + 1))
    lead_a = a[:, HALF - 1] >= b[:, HALF - 1]
    v4 = np.where(i < HALF, np.maximum(a, b), np.where(lead_a[:, None], np.maximum(a, b[:, [HALF - 1]]),
                                                         np.maximum(b, a[:, [HALF - 1]])))
    v4 = np.maximum.accumulate(v4, axis=1)
    nt = len(d["fresh"])
    v0 = np.array([G0.guard_trace(d["race"][t], d["lead"][t])[1] for t in range(nt)])
    v0_calls = G0.guard_trace(d["race"][0], d["lead"][0])[0]
    ga_calls = POP * (np.arange(d["conv_GA"].shape[1]) + 2)
    arms = {"V1": (one, v1), "V2": (one, a), "V4": (v4_calls, v4), "guard": (v0_calls, v0),
            "GA": (ga_calls, np.maximum.accumulate(d["conv_GA"], axis=1)),
            "HGA": (ga_calls, np.maximum.accumulate(d["conv_HGA"], axis=1))}
    return arms, d["fresh"]


ALL_ARMS = ("guard", "GA", "HGA", "V1", "V2", "V4")


def figure(M, K, out, show=ALL_ARMS, tr=None):
    """show = arms to draw. With ALL_ARMS the fresh final value is added as a dashed reference;
    the 3-arm figures (GA, HGA, one variant; 25/11/2026) carry only their three lines."""
    import matplotlib.pyplot as plt
    from ..demo.Demo_SlideFigures import BW, _frame, bw_plot

    arms, fresh = tr if tr is not None else traces(M, K)
    full = tuple(show) == ALL_ARMS
    grid = np.arange(POP, 9040 + 1, POP)
    mean, final = {}, {}
    for arm, (c, Y) in arms.items():
        idx = np.searchsorted(c, grid, side="right") - 1
        m = np.full(grid.size, np.nan)
        ok = idx >= 0
        m[ok] = Y[:, idx[ok]].mean(0)
        m[grid > c[-1]] = np.nan                            # the arm has stopped
        mean[arm], final[arm] = m, Y[:, -1]
    f, ax = plt.subplots(figsize=(7.5, 5.4))
    if full:
        ax.axhline(fresh.mean(), color=BW["fresh"]["color"], lw=1.6, ls="--", label="MetaDE, fresh Evolver (final)")
    for arm in show:
        bw_plot(ax, grid, mean[arm], arm, label="Guard V0 (race)" if arm == "guard" else None)
    nt = len(fresh)
    title = f"1 satellite, {M} APs, {K} users, mean of {nt} channels"
    if GV.FAMILY == "floor45":
        feas = ", ".join(f"{a} {(final[a] > 0).sum()}" for a in ("V1", "V2", "V4", "GA", "HGA") if a in show)
        title += f"\nchannels meeting 4.5 Mbps: {feas}"
    else:
        title += "\nsum-rate, no rate floor, 400 km²"
    ax.set_title(title, fontsize=12)
    ax.set_xlabel("objective calls")
    ax.set_ylabel("best sum-rate so far (Mbps)")
    vals = np.concatenate([mean[a][np.isfinite(mean[a])] for a in show] + ([[fresh.mean()]] if full else []))
    lo = np.percentile(vals, 5) if GV.FAMILY != "floor45" else min(0.0, vals.min())
    top = vals.max()
    ax.set_ylim(lo - 0.04 * (top - lo), top + 0.06 * (top - lo))
    ax.set_xlim(0, 9040 * 1.01)
    # below the axes: inside, it covers GA / HGA / V0 near the bottom in the floor cells
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=True, fontsize=10 if full else 11,
              ncol=4 if full else 3)
    _frame(ax)
    f.tight_layout(pad=1.2)
    f.savefig(out, dpi=220, facecolor="white")
    plt.close(f)


def run(fam):
    GV.use_family(fam)
    folder = os.path.join(GV.OUT, "figs_convergence")
    os.makedirs(folder, exist_ok=True)
    for _, M, K in GV.CELLS:
        if not os.path.exists(GV._path(M, K, "summary.json")):
            continue
        tr = traces(M, K)
        out = os.path.join(folder, f"M{M:03d}_K{K:03d}_sumrate_convergence.png")
        figure(M, K, out, tr=tr)
        print("wrote", out)
        for v in ("V1", "V2", "V4"):                # 3-arm figures: GA, HGA and one variant
            sub = os.path.join(GV.OUT, "figs_convergence_3arms", v)
            os.makedirs(sub, exist_ok=True)
            figure(M, K, os.path.join(sub, f"M{M:03d}_K{K:03d}_GA_HGA_{v}.png"), show=("GA", "HGA", v), tr=tr)


if __name__ == "__main__":
    fam = sys.argv[1] if len(sys.argv) > 1 else "all"
    for f in (("floor45", "users400") if fam == "all" else (fam,)):
        run(f)
