"""Report_SystemView - paper figures and table from Scenario_SystemView (Saturday 05/12/2026).

    cd python && python3 -m metade.scenario.Report_SystemView
Reads results/20_system_view/<family>/S1_M<M>_K<K>.npz and writes, in results/20_system_view/:
  fig_box.(pdf|png)      score per test channel at three sizes (box plots)
  fig_time.(pdf|png)     run time per channel versus network size (log scale)
  fig_cdf.(pdf|png)      CDF of the user rates at 70/150, with the 4.5 Mbps minimum rate
  SYSTEM_TABLE.md        system view at three sizes (+ LaTeX rows in system_table.tex)
PDFs are also copied to the project figures/ folder.
"""

import glob
import os
import re
import shutil

import numpy as np

from ..demo.common import RESULTS
from .Report_Paper import PROJECT_FIGS, STYLE, _frame, _paper_rc

SRC = os.path.join(RESULTS, "20_system_view")
R_MIN = 4.5
ARMS = ("OPS-DE", "GA", "HGA")
KEY = {"OPS-DE": "HMT", "GA": "GA", "HGA": "HGA", "fresh": "fresh"}


def load():
    cells = {}
    for f in glob.glob(os.path.join(SRC, "*", "S1_M*_K*.npz")):
        M, K = map(int, re.findall(r"M(\d+)_K(\d+)", f)[0])
        d = np.load(f)
        cells[(M, K)] = {k: d[k] for k in d.files}
    return dict(sorted(cells.items(), key=lambda kv: (kv[0][1], kv[0][0])))


def _save(f, name):
    for ext in ("pdf", "png"):
        f.savefig(os.path.join(SRC, f"{name}.{ext}"), dpi=300, facecolor="white", bbox_inches="tight",
                  pad_inches=0.02)
    os.makedirs(PROJECT_FIGS, exist_ok=True)
    shutil.copy(os.path.join(SRC, f"{name}.pdf"), os.path.join(PROJECT_FIGS, f"{name}.pdf"))
    print("wrote", name)


def _st(arm):
    s = dict(STYLE[KEY[arm]])
    if s["marker"] is None:
        s["marker"] = "D"
    return s


def fig_box(cells, sizes=((10, 10), (50, 50), (80, 200))):
    import matplotlib.pyplot as plt
    f, axs = plt.subplots(1, len(sizes), figsize=(3.35, 1.75))
    order = ("fresh",) + ARMS
    for i, (ax, mk) in enumerate(zip(axs, sizes)):
        c = cells[mk]
        data = [c["fresh_score"]] + [c[f"{a}|score"] for a in ARMS]
        bp = ax.boxplot(data, widths=0.6, patch_artist=True, showfliers=True,
                        medianprops=dict(color="#1B2430", lw=0.8), whiskerprops=dict(lw=0.6),
                        capprops=dict(lw=0.6), flierprops=dict(marker=".", ms=2.5, mec="#6B7583"))
        for patch, arm in zip(bp["boxes"], order):
            s = _st(arm)
            patch.set(facecolor="white" if arm == "HGA" else s["color"], edgecolor=s["color"], lw=0.7,
                      alpha=1.0 if arm != "HGA" else 1.0)
            if arm == "GA":
                patch.set_hatch("////")
                patch.set_facecolor("white")
        for med, arm in zip(bp["medians"], order):
            med.set_color("white" if arm in ("fresh", "OPS-DE") else "#1B2430")
        ax.set_xticks(range(1, 5), ["MetaDE", "OPS", "GA", "HGA"], rotation=90, fontsize=6.3)
        ax.set_title(f"$A/U$ = {mk[0]}/{mk[1]}", fontsize=7, pad=2)
        ax.tick_params(axis="y", labelsize=6.3)
        if i == 0:
            ax.set_ylabel("score (Mbps)")
        _frame(ax)
    f.tight_layout(w_pad=0.4)
    _save(f, "fig_box")
    plt.close(f)


def fig_time(cells):
    import matplotlib.pyplot as plt
    keys = list(cells)
    x = np.arange(len(keys))
    f, ax = plt.subplots(figsize=(3.35, 1.85))
    for k, arm in enumerate(("fresh",) + ARMS):
        y = [np.median(cells[m]["fresh_time"] if arm == "fresh" else cells[m][f"{arm}|time"]) for m in keys]
        s = _st(arm)
        ax.plot(x + (k - 1.5) * 0.12, y, ls="none", marker=s["marker"], ms=3.4,
                mfc="white" if s["marker"] == "o" else s["color"], mec=s["color"], mew=0.8,
                label="Full MetaDE" if arm == "fresh" else s["label"])
    ax.set_yscale("log")
    ax.set_xticks(x, [f"{m}/{k}" for m, k in keys], rotation=90, fontsize=5.6)
    ax.set_xlim(-0.6, len(keys) - 0.4)
    ax.set_ylabel("run time per channel (s)")
    ax.set_xlabel("network size $A/U$")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.25), ncol=4, frameon=False, columnspacing=0.8,
              handletextpad=0.3)
    ax.grid(axis="y", which="major", color="#DCE2E8", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    _save(f, "fig_time")
    plt.close(f)


def fig_cdf(cells, mk=(70, 150)):
    import matplotlib.pyplot as plt
    c = cells[mk]
    f, ax = plt.subplots(figsize=(3.35, 1.85))
    for arm in ARMS:
        r = np.sort(c[f"{arm}|rate"].ravel())
        r = np.maximum(r, 1e-2)
        y = np.arange(1, r.size + 1) / r.size
        s = _st(arm)
        ax.step(r, y, where="post", color=s["color"], lw=1.0, label=s["label"])
        idx = np.searchsorted(y, np.linspace(0.08, 0.92, 7))
        ax.plot(r[idx], y[idx], ls="none", marker=s["marker"], ms=3.6,
                mfc="white" if s["marker"] == "o" else s["color"], mec=s["color"], mew=0.8)
    ax.axvline(R_MIN, color="#1B2430", lw=0.8, ls=(0, (3, 2)), label="minimum rate")
    ax.set_xscale("log")
    ax.set_xlim(1, 300)
    ax.set_xlabel("user rate (Mbps)")
    ax.set_ylabel("CDF")
    ax.set_ylim(0, 1)
    h, l = ax.get_legend_handles_labels()
    from matplotlib.lines import Line2D
    hh = []
    for arm in ARMS:
        s = _st(arm)
        hh.append(Line2D([], [], color=s["color"], lw=1.0, marker=s["marker"], ms=3.6,
                         mfc="white" if s["marker"] == "o" else s["color"], mec=s["color"]))
    hh.append(h[l.index("minimum rate")])
    ax.legend(hh, list(ARMS) + ["minimum rate"], loc="upper left", frameon=False, fontsize=6.5)
    _frame(ax)
    _save(f, "fig_cdf")
    plt.close(f)


def table(cells, sizes=((10, 10), (50, 50), (70, 150))):
    rows, tex = [], []
    for mk in sizes:
        c = cells[mk]
        for arm in ARMS:
            sc, r = c[f"{arm}|score"], c[f"{arm}|rate"]
            feas = sc > 0
            row = {
                "size": f"{mk[0]}/{mk[1]}", "arm": arm,
                "feas": int(feas.sum()),
                "sum": float(sc[feas].mean()) if feas.any() else float("nan"),
                "min": float(r.min(1).mean()),
                "p5": float(np.percentile(r, 5)),
                "below": float(100 * (r < R_MIN - 1e-6).mean()),
                "sat": float(100 * (c[f"{arm}|sat"] > 0).mean()),
                "naps": float(c[f"{arm}|naps"].mean()),
                "time": float(np.median(c[f"{arm}|time"])),
            }
            rows.append(row)
    L = ["# System view at three sizes (test channels, 6,020 evaluations each, Saturday 05/12/2026)", "",
         "feas = channels meeting the floor (of 20); sum = mean sum-rate over those channels (Mbps); "
         "min = mean over channels of the smallest user rate; p5 = 5th percentile of all user rates; "
         "below = % of users under 4.5 Mbps; sat = % of users served by the satellite; "
         "APs = mean number of serving APs per user; time = median run time (s, 8 runs in parallel).", "",
         "| size | method | feas | sum | min | p5 | below % | sat % | APs | time (s) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for w in rows:
        L.append(f"| {w['size']} | {w['arm']} | {w['feas']} | {w['sum']:.0f} | {w['min']:.2f} | {w['p5']:.2f} | "
                 f"{w['below']:.1f} | {w['sat']:.0f} | {w['naps']:.2f} | {w['time']:.2f} |")
        tex.append(f"{w['size']} & {w['arm']} & {w['feas']} & {w['sum']:,.0f} & {w['min']:.2f} & "
                   f"{w['below']:.1f} & {w['sat']:.0f} & {w['naps']:.1f} & {w['time']:.1f} \\\\")
    open(os.path.join(SRC, "SYSTEM_TABLE.md"), "w").write("\n".join(L) + "\n")
    open(os.path.join(SRC, "system_table.tex"), "w").write("\n".join(tex) + "\n")
    print("\n".join(L))


def run():
    _paper_rc()
    cells = load()
    print(len(cells), "sizes")
    fig_box(cells)
    fig_time(cells)
    fig_cdf(cells)
    table(cells)


if __name__ == "__main__":
    run()
