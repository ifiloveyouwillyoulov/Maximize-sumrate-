"""Demo_SlideFigures - the two numerical-result figures used in the defence deck.

Reads only artefacts already written by other demos, so nothing here invents a
number:

    results/convergence_<obj>.npz        Demo_Convergence_Rate / _EE
                                         conv_GA, conv_HGA, conv_MetaDE  (20 x 300)
    results/full_pipeline_<obj>.json     Demo_FullPipeline  (equal-budget arms)
    results/full_pipeline_<obj>_minrate.json

and writes

    results/fig_sumrate.png
    results/fig_minrate.png
    results/fig_cost.png         cumulative calls vs. problems (arithmetic only)
    results/fig_blind_loss.png   blind-reuse loss, one dot per (source, target)
    results/fig_race_regret.png  regret of the generation-30 race (appendix)

Each figure has two panels:

    left   convergence against Executor generation, mean over the 20 channel
           realizations.  The Evolver cost is NOT on this axis - that is the
           cost Transfer Learning removes, and the right panel is where it is
           paid for.
    right  final value at an equal objective-call budget, with the call count
           printed inside every bar.

Run:
    python3 -m metade.demo.Demo_SlideFigures
"""

import json
import os
import sys
import warnings

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams

from .common import result_path, save_panels

rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"],
    "font.size": 16, "axes.labelsize": 17, "axes.titlesize": 18,
    "xtick.labelsize": 15, "ytick.labelsize": 15, "legend.fontsize": 15,
    "axes.linewidth": 0.9,
})

NAVY, RED, GREY, LGREY = "#0A2D5E", "#C8102E", "#6B7583", "#A9B2BC"

# Black-and-white-safe line style ("phiên bản hình mới", docs/FIGURE_STYLE.md).
# Every method keeps one colour AND one marker in every figure, so a grey
# print still separates them. Legend names carry no call counts.
BW = {"fresh":  dict(label="MetaDE, fresh Evolver",   color=NAVY,      marker=None, lw=2.4),
      "guard":  dict(label="Guarded transfer, k = 5", color=RED,       marker="*",  lw=2.4),
      "GA":     dict(label="GA",                      color=GREY,      marker="^",  lw=1.9),
      "HGA":    dict(label="HGA",                     color="#5B6B7C", marker="o",  lw=1.9)}
BW_ORDER = ("fresh", "guard", "GA", "HGA")
# Guard variants of PROGRESS §33 (24/11/2026). Kept out of BW_ORDER, which the old figures loop over.
BW.update({"V1": dict(label="Guard V1", color="#8B0A1E", marker="s", lw=2.2),
           "V2": dict(label="Guard V2", color="#E07B00", marker="D", lw=2.2),
           "V4": dict(label="Guard V4", color="#7B3FA0", marker="v", lw=2.2)})
VARIANT_ORDER = ("V1", "V2", "V4")


def bw_plot(ax, x, y, arm, logx=False, every_point=False, label=None):
    """One BW-style line: solid, with markers spaced evenly along the axis
    (every 0.3 decade on a log axis, every 30 points on a linear one) and
    staggered per method so the markers of two lines do not sit on each other.
    every_point=True puts a marker on every point (per-channel plots)."""
    st, k = BW[arm], (BW_ORDER + VARIANT_ORDER).index(arm)
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(y)
    x, y = x[ok], y[ok]
    mk = st["marker"]
    if mk is None or every_point:
        every = None
    elif logx:
        at = 10 ** np.arange(np.log10(x[0]) + 0.15 + 0.07 * k, np.log10(x[-1]), 0.3)
        every = sorted(set(int(np.argmin(np.abs(np.log10(x) - np.log10(a)))) for a in at))
    else:
        every = (8 * k, 30)
    ax.plot(x, y, "-", color=st["color"], lw=st["lw"], label=label or st["label"], marker=mk,
            markevery=every,
            ms=(10 if mk == "*" else 7) if every_point else (13 if mk == "*" else 8.5),
            mfc="white" if mk == "o" else st["color"], mec=st["color"], mew=1.6,
            # dense per-channel markers: keep the hollow circle above the star
            zorder=(4 if arm == "HGA" else 3) if every_point else (3 if arm == "guard" else 2))

ARMS = [("fresh (paper MetaDE)", "Fresh\nEvolver", NAVY),
        ("guard k=5 probe=30", "Guarded\ntransfer", RED),
        ("GA @8,500", "GA", GREY),
        ("HGA @8,500", "HGA", LGREY)]


def _frame(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#DCE2E8", lw=0.8)
    ax.set_axisbelow(True)


def convergence_panel(ax, obj, scale, ylab):
    """Prefer equal_channels_<obj>.npz - same channels and same MetaDE as the
    bar panel.  Fall back to convergence_<obj>.npz, which is a DIFFERENT
    experiment (thesis MetaDE, channel seeds 100..119); the title says so."""
    eq = result_path(f"equal_channels_{obj}.npz")
    if os.path.exists(eq):
        d = np.load(eq)
        series = (("conv_GA", "GA", GREY, "--", 2.0),
                  ("conv_HGA", "HGA", NAVY, "-", 2.0),
                  ("conv_guard", "Guarded transfer", RED, "-", 2.6))
        title = "Convergence  (same 20 channels as the right panel)"
        ref = float(d["fresh"].mean()) / scale
    else:
        d = np.load(result_path(f"convergence_{obj}.npz"))
        series = (("conv_GA", "GA", GREY, "--", 2.0),
                  ("conv_HGA", "HGA", NAVY, "-", 2.0),
                  ("conv_MetaDE", "MetaDE", RED, "-", 2.6))
        title = "Convergence  (separate run; Evolver cost not on this axis)"
        ref = None

    gens = np.arange(1, d[series[0][0]].shape[1] + 1)
    for key, lab, col, ls, lw in series:
        ax.plot(gens, d[key].mean(axis=0) / scale, ls, color=col, lw=lw, label=lab)
    if ref is not None:
        ax.axhline(ref, color="#1A2B33", lw=1.4, ls=":",
                   label="Fresh Evolver (365,040 calls)")
    ax.set_xlabel("Executor generation")
    ax.set_ylabel(ylab)
    ax.set_title(title, color=NAVY, pad=10)
    ax.set_xlim(0, gens[-1])
    ax.legend(loc="lower right", frameon=True, framealpha=1.0, edgecolor="#C5CCD4")
    _frame(ax)


def budget_panel(ax, js, scale, ylab, title, labels=True):
    d = json.load(open(result_path(js), encoding="utf-8"))
    vals = [d[k]["mean_value"] / scale for k, _, _ in ARMS]
    xs = np.arange(len(ARMS))
    hi = max(vals)
    ax.bar(xs, vals, 0.62, color=[c for _, _, c in ARMS],
           edgecolor="#1A2B33", linewidth=0.9)
    for x, v, (k, _, _) in zip(xs, vals, ARMS):
        if not labels:
            continue
        loss, feas = d[k]["mean_loss"], d[k]["feasible"]
        tag = ("reference" if loss == 0 else
               "match" if loss < 0.01 else f"−{loss:.2f}%")
        if feas < 1.0:
            tag += f"\n{100 * feas:.0f}% feasible"
        ax.text(x, v + 0.022 * hi, tag, ha="center", va="bottom",
                color="#1A2B33", linespacing=1.25)
        ax.text(x, 0.035 * hi, f"{d[k]['calls_per_run']:,}", ha="center",
                va="bottom", color="white", fontsize=14)
    ax.set_xticks(xs)
    ax.set_xticklabels([n for _, n, _ in ARMS], linespacing=1.15)
    ax.set_ylabel(ylab)
    ax.set_title(title, color=NAVY, pad=10)
    ax.set_ylim(0, hi * 1.24)
    _frame(ax)


def build(obj, scale, ylab, budget_title):
    f, axs = plt.subplots(1, 2, figsize=(13.2, 4.3))
    convergence_panel(axs[0], obj, scale, ylab)
    budget_panel(axs[1], f"full_pipeline_{obj}.json", scale, ylab, budget_title)
    f.tight_layout(pad=1.5)
    out = result_path(f"fig_{obj}.png")
    f.savefig(out, dpi=260, facecolor="white", transparent=False)
    save_panels(f, out)
    plt.close(f)
    print("wrote", out)
    return out


def worst_user_panel(ax, obj, title, tag="minrate", floor=3.0):
    """The literal 'no user left behind' picture: the rate of the WORST-served
    user on each of the 20 target channels, with and without the floor.

    Read from full_pipeline_<obj>.npz        (no floor)
         and full_pipeline_<obj>_minrate.npz (floor R_k >= 3 Mbps),
    keys minrate_fresh / minrate_guard5 / minrate_HGA_8500.
    """
    free = np.load(result_path(f"full_pipeline_{obj}.npz"))
    con = np.load(result_path(f"full_pipeline_{obj}_{tag}.npz"))
    ch = np.arange(1, len(con["minrate_fresh"]) + 1)

    ax.axhline(floor, color=RED, lw=1.4, ls="--", label=f"Floor, {floor:g} Mbps")
    # BW style of docs/FIGURE_STYLE.md; GA's worst-user rate was not stored
    for arm, key in (("fresh", "minrate_fresh"), ("guard", "minrate_guard5"),
                     ("HGA", "minrate_HGA_8500")):
        bw_plot(ax, ch, con[key], arm, every_point=True)
    ax.plot(ch, free["minrate_fresh"], "x:", color=NAVY, lw=1.6, ms=7, mew=1.6,
            label="MetaDE, fresh Evolver, no floor")

    ax.set_xlabel("Channel realization")
    ax.set_ylabel("Rate of the worst-served user  (Mbps)")
    ax.set_title(title, color=NAVY, pad=10)
    ax.set_xlim(0.5, ch[-1] + 0.5)
    top = max(floor, *(con[k].max() for k in ("minrate_fresh", "minrate_guard5",
                                                "minrate_HGA_8500")))
    ax.set_ylim(-0.08 * top, 1.2 * top)
    ax.set_xticks([1, 5, 10, 15, 20])
    ax.legend(loc="center", bbox_to_anchor=(0.5, 0.42), ncol=1, frameon=True,
              framealpha=1.0, edgecolor="#C5CCD4", fontsize=14)
    _frame(ax)


def build_constrained(tag="minrate", floor=3.0):
    """The hard R_k >= floor result - sum-rate only (EE is out of scope).
    tag "minrate" = 3 Mbps, "minrate45" = 4.5 Mbps (ITU-R M.2410 floor)."""
    f, axs = plt.subplots(1, 2, figsize=(13.2, 4.3))
    budget_panel(axs[0], f"full_pipeline_sumrate_{tag}.json", 1.0,
                 "Mean sum-rate  (Mbps)", "Equal budget under the floor", labels=False)
    worst_user_panel(axs[1], "sumrate", "Worst-served user, per channel", tag, floor)
    f.tight_layout(pad=1.5)
    out = result_path(f"fig_{tag}.png")
    f.savefig(out, dpi=260, facecolor="white", transparent=False)
    save_panels(f, out)
    plt.close(f)
    print("wrote", out)
    return out


# ---------------------------------------------------------------------------
# Figures A, B, C of docs/FIGURES_TO_BUILD.md - sum-rate only.
# ---------------------------------------------------------------------------

def _save(f, name):
    f.tight_layout(pad=1.5)
    out = result_path(name)
    f.savefig(out, dpi=260, facecolor="white", transparent=False)
    if len(f.axes) > 1:
        save_panels(f, out)
    plt.close(f)
    print("wrote", out)
    return out


def build_cost():
    """Figure A - cumulative objective calls against the number of problems R.
    Pure arithmetic on the budgets; reads no file."""
    A, Cg, Cb, L = 365_040, 8_500, 6_020, 5
    R = np.arange(1, 21)
    C0 = A * R                  # full MetaDE on every problem
    C2 = L * A + Cg * R         # library once, then guard k=5 per problem
    C1 = A + (R - 1) * Cb       # one Evolver, then blind reuse
    r_star = L * A / (A - Cg)

    f, ax = plt.subplots(figsize=(10.8, 3.7))
    ax.plot(R, C0, "-", color=NAVY, lw=2.0, label="MetaDE (full run every time)")
    ax.plot(R, C2, "-", color=RED, lw=2.6, label="Guard k=5 (library + 8,500/run)")
    ax.plot(R, C1, "--", color=GREY, lw=2.0, label="Blind reuse")
    ax.axvline(r_star, color="#1A2B33", lw=0.9, ls="--")
    ax.text(r_star + 0.3, 1.1e6, f"break-even: R = {r_star:.2f}\n"
            f"\u2192 profitable from the {int(np.ceil(r_star))}th",
            color="#1A2B33", fontsize=14, va="top", linespacing=1.3)
    for c, col in ((C0, NAVY), (C2, RED)):
        ax.text(R[-1] + 0.35, c[-1], f"{c[-1] / 1e6:.2f}M", color=col,
                fontsize=14, ha="left", va="center")
    ax.text(R[-1], C1[-1] * 0.78, "cheaper, but 3% of runs lose 10%",
            color=GREY, fontsize=13, ha="right", va="top")
    ax.annotate("", xy=(R[-1], C2[-1]), xytext=(R[-1], C0[-1]),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.2))
    ax.text(R[-1] - 0.4, np.sqrt(C0[-1] * C2[-1]),
            f"{C0[-1] / C2[-1]:.1f}\u00d7 cheaper", color=RED, fontsize=14,
            ha="right", va="center")
    ax.set_yscale("log")
    ax.set_ylim(2e5, 2e7)
    ax.set_xlim(0.5, R[-1] + 2.6)
    ax.set_xticks([1, 5, 10, 15, 20])
    ax.set_xlabel("Problems solved  R  (channel realizations)")
    ax.set_ylabel("Cumulative objective calls")
    ax.legend(loc="upper left", frameon=True, framealpha=1.0,
              edgecolor="#C5CCD4", fontsize=13)
    _frame(ax)
    return _save(f, "fig_cost.png")


def _sumrate_runs():
    d = np.load(result_path("full_pipeline_sumrate.npz"))
    return d["conv"], d["fresh"]          # (5 sources, 20 targets, 300), (20,)


def build_blind_loss():
    """Figure B - every (source, target) pair of blind reuse as one dot.
    The shape is a cliff: either ~free or ~10% lost, nothing in between."""
    conv, fresh = _sumrate_runs()
    b = (100 * (fresh[None, :] - conv[:, :, -1]) / fresh[None, :]).ravel()
    bad = b > 5.0
    rng = np.random.default_rng(0)
    y = rng.uniform(-1, 1, b.size)

    f, ax = plt.subplots(figsize=(11.5, 2.8))
    ax.axvspan(1.05, 10, color="#EEF1F4", lw=0)
    ax.text(5.5, 1.55, "nothing between 1% and 10%", color=GREY, fontsize=14,
            ha="center", va="center", style="italic")
    ax.scatter(b[~bad], y[~bad], s=34, color=GREY, alpha=0.45, lw=0)
    ax.scatter(b[bad], y[bad] * 0.5, s=80, color=RED, lw=0)
    n0 = int((b < 0.01).sum())
    ax.text(0.35, -1.75, f"{n0} of {b.size} pairs lose < 0.01%",
            color="#1A2B33", fontsize=14, ha="left", va="center")
    ax.text(b[bad].min() - 0.25, -1.75, f"{bad.sum()} pairs lose "
            f"{b[bad].mean():.1f}%", color=RED, fontsize=14, ha="right",
            va="center")
    ax.set_xlim(-0.4, 11)
    ax.set_ylim(-2.3, 2.1)
    ax.set_yticks([])
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.set_xlabel("Loss of blind reuse vs. fresh Evolver  (%)")
    return _save(f, "fig_blind_loss.png")


def build_race_regret(probe=30):
    """Figure C (appendix) - regret of picking the generation-`probe` leader
    instead of the eventual best candidate, per target channel."""
    conv, _ = _sumrate_runs()
    n = conv.shape[1]
    pick = np.argmax(conv[:, :, probe - 1], axis=0)
    final = conv[:, :, -1]
    best = final.max(axis=0)
    regret = 100 * (best - final[pick, np.arange(n)]) / best
    worst = 100 * (best - final.min(axis=0)) / best
    floor = 1e-5
    ch = np.arange(1, n + 1)
    hit = regret <= 0

    f, ax = plt.subplots(figsize=(10.8, 3.7))
    ax.axhline(worst.max(), color=GREY, lw=1.6, ls="--")
    ax.text(n, worst.max() * 0.62, "if the worst candidate were picked "
            f"({worst.max():.2f}%)", color=GREY, fontsize=14, ha="right",
            va="top")
    ax.scatter(ch[~hit], np.maximum(regret[~hit], floor), s=60, color=RED,
               zorder=3, label="guard picked a non-best candidate")
    ax.scatter(ch[hit], np.full(hit.sum(), floor), s=60, facecolor="none",
               edgecolor=RED, lw=1.6, zorder=3, label="guard picked the best (0)")
    ax.text(n, 4e-3, f"misses the best candidate on {(~hit).sum()}/{n} "
            f"channels \u2014\nbut never loses more than {regret.max():.3f}%",
            color="#1A2B33", fontsize=14, ha="right", va="center",
            linespacing=1.3)
    ax.set_yscale("log")
    ax.set_ylim(floor * 0.5, 30)
    ax.set_xlim(0.5, n + 0.5)
    ax.set_xticks([1, 5, 10, 15, 20])
    ax.set_xlabel("Channel realization")
    ax.set_ylabel("Regret vs. best candidate  (%)")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.82), frameon=True,
              framealpha=1.0, edgecolor="#C5CCD4", fontsize=13)
    _frame(ax)
    return _save(f, "fig_race_regret.png")


def build_guard_budget():
    """Guard k=5 on the equal-budget call axis of Demo_PaperMetaDE (sum-rate,
    channels 100..109). GA / HGA / paper MetaDE come from
    paper_metade_sumrate.npz, the guard from guard_equal_budget_sumrate.npz
    (Demo_GuardEqualBudget). The guard curve stops at its own 8,500 calls."""
    p = np.load(result_path("paper_metade_sumrate.npz"))
    g = np.load(result_path("guard_equal_budget_sumrate.npz"))
    cp, end = p["checkpoints"], int(g["calls"])

    f, ax = plt.subplots(figsize=(10.8, 3.7))
    ok = cp <= end
    gx = np.append(cp[ok], end)
    gy = np.append(g["curve_guard"][:, ok].mean(axis=0), g["final_guard"].mean())
    curves = {"fresh": (cp, p["curve_MetaDE (paper)"].mean(axis=0)), "guard": (gx, gy),
              "GA": (cp, p["curve_GA"].mean(axis=0)), "HGA": (cp, p["curve_HGA"].mean(axis=0))}
    for arm in BW_ORDER:
        bw_plot(ax, *curves[arm], arm, logx=True)
    ax.plot(end, gy[-1], "*", color=RED, ms=20, mec="white", mew=0.8, zorder=4)
    ax.set_xscale("log")
    ax.set_xlim(cp[0], cp[-1] * 1.15)
    ax.set_ylim(220, 332)
    ax.set_xlabel("Objective-function calls per channel  (log scale)")
    ax.set_ylabel("Best sum-rate  (Mbps)")
    ax.legend(loc="lower right", frameon=True, framealpha=1.0,
              edgecolor="#C5CCD4", fontsize=13)
    _frame(ax)
    return _save(f, "fig_guard_budget.png")


def build_sumrate_convergence():
    """Convergence only, on the objective-call axis, so the fresh Evolver is a
    real curve and not a horizontal reference line. Same 20 channels and seeds
    as fig_sumrate.png (channels 3100..3119). Reads equal_channels_sumrate.npz
    (GA, HGA) and equal_channels_sumrate_trace.npz
    (Demo_ConvergenceEqualChannels trace: fresh call trace, guard race).
    Each line has its own marker so the figure also reads in black and white."""
    from .Demo_FullPipeline import N_SOURCES, POP, PROBE
    e = np.load(result_path("equal_channels_sumrate.npz"))
    tr = np.load(result_path("equal_channels_sumrate_trace.npz"))
    nt, gens = e["conv_GA"].shape

    def sample(calls, vals, grid):
        i = np.searchsorted(calls, grid, side="right") - 1
        return np.where(i >= 0, vals[np.clip(i, 0, None)], np.nan)

    i = np.arange(gens)
    g_calls = np.where(i < PROBE, N_SOURCES * POP * (i + 2),
                       N_SOURCES * POP * (PROBE + 1) + POP * (i - PROBE + 1))
    ga_calls = POP * (i + 2)
    fc, fv, ft = tr["fresh_calls"], tr["fresh_vals"], tr["fresh_target"]
    race = tr["race"]
    g_best = [np.maximum.accumulate(np.where(i < PROBE, race[t].max(axis=0), race[t, tr["lead"][t]]))
              for t in range(nt)]
    runs = {"fresh": [(fc[ft == t].astype(float), fv[ft == t]) for t in range(nt)],
            "guard": [(g_calls.astype(float), g_best[t]) for t in range(nt)],
            "GA": [(ga_calls.astype(float), e["conv_GA"][t]) for t in range(nt)],
            "HGA": [(ga_calls.astype(float), e["conv_HGA"][t]) for t in range(nt)]}

    f, ax = plt.subplots(figsize=(10.8, 4.4))
    for arm in BW_ORDER:
        end = max(c[-1] for c, _ in runs[arm])
        grid = np.geomspace(20, end, 400)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)       # grid points before a run's first call
            y = np.nanmean(np.stack([sample(c, v, grid) for c, v in runs[arm]]), axis=0)
        bw_plot(ax, grid, y, arm, logx=True)
    ax.set_xscale("log")
    ax.set_xlim(20, tr["fresh_calls"].max() * 1.15)
    ax.set_xlabel("Objective-function calls per channel  (log scale)")
    ax.set_ylabel("Best sum-rate  (Mbps)")
    ax.set_title("Convergence of the sum-rate  (same 20 channels, mean)", color=NAVY, pad=10)
    ax.legend(loc="lower right", frameon=True, framealpha=1.0, edgecolor="#C5CCD4", fontsize=13)
    _frame(ax)
    return _save(f, "fig_sumrate_convergence.png")


def build_sumrate_convergence_gen():
    """Convergence only, on the executor-generation axis of fig_sumrate.png
    (same 20 channels). Fresh is the curve of the executor that produced the
    fresh Evolver's final answer - on all 20 channels a power-up executor of
    300 generations (equal_channels_sumrate_fresh_executor.npz,
    Demo_ConvergenceEqualChannels best_executor). The Evolver's other ~250
    executors are not on this axis. One marker style per line."""
    e = np.load(result_path("equal_channels_sumrate.npz"))
    fx = np.load(result_path("equal_channels_sumrate_fresh_executor.npz"))
    gens = np.arange(1, e["conv_GA"].shape[1] + 1)
    conv = {"fresh": fx["conv"], "guard": e["conv_guard"], "GA": e["conv_GA"], "HGA": e["conv_HGA"]}
    f, ax = plt.subplots(figsize=(10.8, 4.4))
    for arm in BW_ORDER:
        bw_plot(ax, gens, conv[arm].mean(axis=0), arm)
    ax.set_xlim(0, gens[-1])
    ax.set_xlabel("Executor generation")
    ax.set_ylabel("Sum-rate  (Mbps)")
    ax.set_title("Convergence of the sum-rate  (same 20 channels, mean)", color=NAVY, pad=10)
    ax.legend(loc="lower right", frameon=True, framealpha=1.0, edgecolor="#C5CCD4", fontsize=13)
    _frame(ax)
    return _save(f, "fig_sumrate_convergence_gen.png")


def build_minrate_convergence(tag="minrate45", floor=4.5):
    """Convergence under the hard floor, BW style: guard k=5 against the TUNED
    GA / HGA, executor-generation axis (first 300 generations).
    Reads convergence_<tag>.npz (Demo_Convergence_MinRate <objective>)."""
    d = np.load(result_path(f"convergence_{tag}.npz"))
    gens = np.arange(1, d["conv_guard"].shape[1] + 1)
    f, ax = plt.subplots(figsize=(10.8, 4.4))
    for arm, key, lab in (("guard", "conv_guard", None),
                          ("GA", "conv_GA (tuned)", "GA (tuned)"),
                          ("HGA", "conv_HGA (tuned)", "HGA (tuned)")):
        bw_plot(ax, gens, d[key][:, :gens.size].mean(axis=0), arm, label=lab)
    ax.set_xlim(0, gens[-1])
    ax.set_xlabel("Executor generation")
    ax.set_ylabel("Sum-rate  (Mbps)")
    ax.set_title(f"Convergence under the {floor:g} Mbps floor  (same 20 channels, mean)",
                 color=NAVY, pad=10)
    ax.legend(loc="lower right", frameon=True, framealpha=1.0, edgecolor="#C5CCD4", fontsize=13)
    _frame(ax)
    return _save(f, f"fig_{tag}_convergence.png")


if __name__ == "__main__":
    if sys.argv[1:2] == ["minrate_convergence"]:
        build_minrate_convergence("minrate45", 4.5)
        build_minrate_convergence("minrate", 3.0)
        raise SystemExit
    if sys.argv[1:] == ["sumrate_convergence"]:
        build_sumrate_convergence()
        raise SystemExit
    if sys.argv[1:] == ["minrate45"]:
        build_constrained("minrate45", 4.5)
        raise SystemExit
    if sys.argv[1:] == ["guard_budget"]:
        build_guard_budget()
        raise SystemExit
    if sys.argv[1:] == ["sumrate_convergence_gen"]:
        build_sumrate_convergence_gen()
        raise SystemExit
    build("sumrate", 1.0, "Sum-rate  (Mbps)", "Equal budget,  8,500 calls")
    build_constrained()
    build_cost()
    build_blind_loss()
    build_race_regret()


def build_guard_vs_fresh():
    """The proof figure: guarded transfer vs a fresh Evolver run, nothing else.

    Left   paired runtime-to-target, one point per (channel, target).  Below
           the diagonal means the guard got there in fewer calls.  This is
           exactly the input of the Wilcoxon signed-rank test.
    Right  median runtime-to-target at each target, with the paired p-value.

    Reads results/resource_proof_sumrate.npz (Demo_ResourceProof).
    """
    from scipy.stats import wilcoxon
    d = np.load(result_path("resource_proof_sumrate.npz"),
                allow_pickle=True)
    g = d["rt_Guard k=5"].astype(float)
    fr = d["rt_MetaDE (fresh)"].astype(float)
    eps = [1e-2, 1e-3, 1e-4]
    marks = ["o", "s", "^"]

    f, axs = plt.subplots(1, 2, figsize=(10.8, 3.7))

    ax = axs[0]
    lo, hi = 2e2, 1.2e4
    ax.fill_between([lo, hi], [lo, hi], [lo, lo], color="#E1F0E6", lw=0)
    ax.plot([lo, hi], [lo, hi], color="#1A2B33", lw=1.0, ls="--")
    nbet = 0
    for j, (e, m) in enumerate(zip(eps, marks)):
        ok = np.isfinite(fr[:, j]) & np.isfinite(g[:, j])
        ax.scatter(fr[ok, j], g[ok, j], s=46, marker=m, color=RED,
                   alpha=0.75, lw=0, label=f"$\\varepsilon={e:g}$")
        nbet += int((g[ok, j] < fr[ok, j]).sum())
    ax.text(2.4e2, 6.6e3, "guard slower", color=GREY, fontsize=14)
    ax.text(2.4e2, 2.3e2, f"guard faster \u2014 {nbet} of 60 points",
            color="#0F6E56", fontsize=14)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    ax.set_xlabel("Fresh Evolver — calls to target")
    ax.set_ylabel("Guard $k{=}5$ — calls to target")
    ax.set_title("Paired, one point per (channel, target)", color=NAVY, pad=10)
    ax.legend(loc="center right", frameon=True, framealpha=1.0,
              edgecolor="#C5CCD4", fontsize=14)
    _frame(ax)

    ax = axs[1]
    x = np.arange(len(eps))
    mf = [np.nanmedian(fr[:, j]) for j in range(len(eps))]
    mg = [np.nanmedian(g[:, j]) for j in range(len(eps))]
    ax.bar(x - 0.19, mf, 0.36, color=NAVY, edgecolor="#1A2B33", lw=0.9,
           label="Fresh Evolver")
    ax.bar(x + 0.19, mg, 0.36, color=RED, edgecolor="#1A2B33", lw=0.9,
           label="Guard $k{=}5$")
    for j, e in enumerate(eps):
        ok = np.isfinite(fr[:, j]) & np.isfinite(g[:, j])
        p = wilcoxon(fr[ok, j], g[ok, j]).pvalue
        ax.text(j, max(mf[j], mg[j]) * 1.06,
                f"$\\times${mf[j]/mg[j]:.1f}\n$p={p:.1e}$", ha="center",
                va="bottom", color="#1A2B33", fontsize=14, linespacing=1.25)
    ax.set_xticks(x)
    ax.set_xticklabels([f"$\\varepsilon={e:g}$" for e in eps])
    ax.set_ylabel("Median calls to target")
    ax.set_ylim(0, max(mf) * 1.42)
    ax.set_title("Wilcoxon signed-rank, 20 channels", color=NAVY, pad=10)
    ax.legend(loc="upper left", frameon=True, framealpha=1.0,
              edgecolor="#C5CCD4", fontsize=14)
    _frame(ax)

    return _save(f, "fig_guard_vs_fresh.png")


def build_percall():
    """The counter-figure to the method diagram: "more features must cost more".

    Left   cost of ONE objective call, in units of tau_f, split into the
           objective itself and the DE operator.  The two bars are the same
           length - the guard's extra machinery does not make a call dearer.
    Right  the same two algorithms counted in calls.  That is where the 43x is.

    Reads results/compute_cost_sumrate.json  (Demo_ComputeCost) and, if it
    exists, results/ctrl_cost.json (Demo_CtrlCost) for tau_ctrl.  No number is
    typed in here.
    """
    d = json.load(open(result_path("compute_cost_sumrate.json"), encoding="utf-8"))
    arms = [("Fresh MetaDE", "Fresh Evolver"), ("Guard k=5", "Guarded transfer")]

    tau_f, alpha, fe = {}, {}, {}
    for key, _ in arms:
        fe[key] = d[key]["calls"]
        tau_f[key] = 1e6 * d[key]["objective_s"] / fe[key]
        alpha[key] = d[key]["overhead_us_per_call"] / tau_f[key]

    cpath = result_path("ctrl_cost.json")
    gamma = None
    if os.path.exists(cpath):
        c = json.load(open(cpath, encoding="utf-8"))
        if c.get("tau_ctrl_over_tau_f"):
            gamma = c["tau_ctrl_over_tau_f"]

    f, (a0, a1) = plt.subplots(1, 2, figsize=(13.2, 4.6),
                               gridspec_kw={"width_ratios": [1.25, 1]})

    # ---- left: cost of one call, in units of tau_f --------------------------
    y = np.arange(len(arms))[::-1]
    for yi, (key, lab) in zip(y, arms):
        a0.barh(yi, 1.0, 0.52, color=NAVY)
        a0.barh(yi, alpha[key], 0.52, left=1.0, color=RED)
        a0.text(1 + alpha[key] + 0.06, yi, f"{1 + alpha[key]:.3f}",
                va="center", fontsize=17, color="#1A2B33")
    a0.text(0.5, y[0] + 0.42, r"objective  $\tau_f$", ha="center", va="bottom",
            color=NAVY, fontsize=15)
    a0.text(1 + alpha[arms[0][0]] / 2, y[0] + 0.42, r"DE operator  $\tau_{op}$",
            ha="center", va="bottom", color=RED, fontsize=15)

    diff = 100 * ((1 + alpha[arms[1][0]]) / (1 + alpha[arms[0][0]]) - 1)
    a0.text(0.03, y[1] - 0.52, f"the two differ by {diff:.1f} %",
            fontsize=16, color="#1A2B33", va="center")

    if gamma:
        a0.text(0.03, y[1] - 0.84,
                r"control logic  $\tau_{ctrl}/\tau_f$ = "
                f"{gamma:.5f}   (once per run, not per call)",
                fontsize=15, color=GREY, va="center")

    a0.set_yticks(y)
    a0.set_yticklabels([lab for _, lab in arms])
    a0.set_xlim(0, 1 + max(alpha.values()) + 0.42)
    a0.set_ylim(y[1] - 1.1, y[0] + 0.95)
    a0.set_xlabel(r"Cost of one objective call   (units of $\tau_f$)")
    a0.set_title("Per call: the same", color=NAVY, pad=10)
    a0.spines[["top", "right", "left"]].set_visible(False)
    a0.grid(axis="x", color="#DCE2E8", lw=0.8)
    a0.set_axisbelow(True)

    # ---- right: number of calls --------------------------------------------
    x = np.arange(2)
    vals = [fe[k] for k, _ in arms]
    a1.bar(x, vals, 0.55, color=[NAVY, RED], edgecolor="#1A2B33", linewidth=0.9)
    for xi, v in zip(x, vals):
        a1.text(xi, v * 1.35, f"{v:,}", ha="center", fontsize=16, color="#1A2B33")
    a1.set_yscale("log")
    a1.set_ylim(1e3, vals[0] * 12)
    a1.set_xticks(x)
    a1.set_xticklabels([lab for _, lab in arms])
    a1.set_ylabel("Objective calls per channel")
    a1.set_title(f"Per channel: {vals[0] / vals[1]:.0f}x fewer", color=NAVY, pad=10)
    a1.annotate("", xy=(0.5, vals[1]), xytext=(0.5, vals[0]),
                arrowprops=dict(arrowstyle="<->", color="#1A2B33", lw=1.4))
    a1.text(0.56, np.sqrt(vals[0] * vals[1]), f"{vals[0] / vals[1]:.1f}x",
            fontsize=18, color="#1A2B33", va="center")
    a1.set_xlim(-0.6, 1.6)
    _frame(a1)

    return _save(f, "fig_percall.png")


def build_race_anatomy(probe=30):
    """Mechanism and payoff in one picture.

    Left   the race on the channel where the library holds bad theta: all k
           Executors start from the same population, three get trapped on a
           local optimum ~10% low, the generation-30 comparison drops them and
           the leader finishes on the fresh-Evolver value.
    Right  worst channel out of 20 at the same order of budget: blind reuse,
           GA and HGA all hit that trap, the guard does not.

    Reads results/full_pipeline_sumrate.npz (Demo_FullPipeline).
    """
    d = np.load(result_path("full_pipeline_sumrate.npz"))
    conv, fresh, ga = d["conv"], d["fresh"], d["ga"]
    loss = lambda v: 100 * (1 - v / fresh)
    blind = loss(conv[:, :, -1])
    t = int(np.argmax(blind.max(axis=0)))              # the trap channel
    c = conv[:, t]
    lead = int(np.argmax(c[:, probe - 1]))
    gens = np.arange(1, c.shape[1] + 1)
    xmax = 150                                      # flat from here to 300

    f, (a0, a1) = plt.subplots(1, 2, figsize=(13.2, 4.8),
                               gridspec_kw={"width_ratios": [1.5, 1]})

    # ---- left: the race on the trap channel --------------------------------
    a0.axvspan(0, probe, color="#EEF1F4", lw=0)
    a0.text(probe / 2, fresh[t] * 1.022, f"race, {probe} gen.", ha="center",
            va="center", color=GREY, fontsize=13)
    a0.axhline(fresh[t], color="#1A2B33", lw=1.4, ls=":")
    a0.text(xmax, fresh[t] * 1.004, "Fresh Evolver  (365,040 calls)",
            ha="right", va="bottom", color="#1A2B33", fontsize=14)
    for s in range(c.shape[0]):
        if s == lead:
            continue
        a0.plot(gens[:probe], c[s, :probe], "-", color=GREY, lw=1.6)
        a0.plot(gens[probe - 1:], c[s, probe - 1:], "--", color=LGREY, lw=1.4)
    a0.plot(gens, c[lead], "-", color=RED, lw=2.8)
    a0.axvline(probe, color="#1A2B33", lw=0.9, ls="--")

    trapped = np.flatnonzero(blind[:, t] > 5)
    names = ", ".join(f"$\\theta^*_{s + 1}$" for s in trapped)
    a0.text(xmax, c[trapped[0], -1] * 0.993,
            f"{names} trapped:  −{blind[trapped, t].mean():.1f}%\n"
            "(blind reuse would stop here)", ha="right", va="top",
            color=GREY, fontsize=14, linespacing=1.25)
    a0.annotate(f"leader $\\theta^*_{lead + 1}$ continues\n"
                f"→ matches fresh, 8,500 calls",
                xy=(probe + 2, c[lead, probe - 1]), xytext=(probe + 30, fresh[t] * 0.955),
                color=RED, fontsize=14, va="center", linespacing=1.25,
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.2))
    a0.set_xlim(0, xmax)
    a0.set_ylim(c[:, 0].min() * 0.985, fresh[t] * 1.03)
    a0.set_xlabel("Executor generation")
    a0.set_ylabel("Sum-rate  (Mbps)")
    a0.set_title(f"Race on channel {t + 1}: same start, $k = {c.shape[0]}$ "
                 "library $\\theta^*$", color=NAVY, pad=10)
    _frame(a0)

    # ---- right: worst channel, every method --------------------------------
    arms = [("Guarded\ntransfer", loss(conv[np.argmax(conv[:, :, probe - 1], 0),
                                            np.arange(conv.shape[1]), -1]).max(),
             "8,500", RED),
            ("Blind\nreuse", blind.max(), "6,020", NAVY),
            ("GA", loss(ga[0, :, 1]).max(), "8,500", GREY),
            ("HGA", loss(ga[1, :, 1]).max(), "8,500", LGREY)]
    x = np.arange(len(arms))
    vals = [v for _, v, _, _ in arms]
    a1.bar(x, vals, 0.62, color=[col for *_, col in arms],
           edgecolor="#1A2B33", linewidth=0.9)
    for xi, (_, v, calls, _) in zip(x, arms):
        a1.text(xi, v + 0.25, f"−{v:.1f}%" if v >= 0.05 else f"−{v:.3f}%",
                ha="center", va="bottom", color="#1A2B33", fontsize=14)
    a1.set_xticks(x)
    a1.set_xticklabels([f"{n}\n{calls}" for n, _, calls, _ in arms],
                       linespacing=1.15, fontsize=14)
    a1.set_ylim(0, max(vals) * 1.25)
    a1.set_ylabel("Worst-case loss vs. fresh  (%)")
    a1.set_title("Worst of 20 channels", color=NAVY, pad=10)
    _frame(a1)

    return _save(f, "fig_race_anatomy.png")
