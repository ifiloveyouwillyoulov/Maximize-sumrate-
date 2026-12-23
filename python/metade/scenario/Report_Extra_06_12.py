"""Report_Extra_06_12 - parameter sensitivity and simple reference points (Sunday 06/12/2026).

    cd python && python3 -m metade.scenario.Report_Extra_06_12
Draft material for the user to approve; nothing here is in main6.tex yet.
  fig_sens.(pdf|png)        channels meeting the minimum rate (of 20 test channels) for each of the
                            5 candidate settings, per size, and the setting chosen by OPS-DE
                            (data: d["race"] of the stored runs, 300 generations, 6,020 calls)
  fig_floor_base.(pdf|png)  fig_floor plus the two simple references of Scenario_Baselines_06_12
  BASELINES.md              per size: channels meeting the minimum rate, mean score, Wilcoxon of
                            OPS-DE against random search
Written to results/21_baselines/ (figures not copied to the project figures/ folder).
"""

import glob
import os
import re

import numpy as np
from scipy.stats import wilcoxon

from ..demo.common import RESULTS
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV
from .Report_Paper import STYLE, _frame, _paper_rc

OUT = os.path.join(RESULTS, "21_baselines")
SYS = os.path.join(RESULTS, "20_system_view")


def _save(f, name):
    for ext in ("pdf", "png"):
        f.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=300, facecolor="white", bbox_inches="tight",
                  pad_inches=0.02)
    print("wrote", name)


def sizes():
    out = []
    for fam in ("floor45small", "floor45"):
        GV.use_family(fam)
        out += [(fam, M, K) for _, M, K in GV.CELLS]
    return sorted(out, key=lambda c: (c[2], c[1]))


def sens_data():
    rows = []
    for fam, M, K in sizes():
        GV.use_family(fam)
        pk = GH.picks(M, K)
        fin = pk["d"]["race"][:, :, -1]                    # 20 channels x 5 settings
        rows.append({"M": M, "K": K, "feas": (fin > 0).sum(0), "mean": fin.mean(0), "v1": int(pk["v1"])})
    return rows


def fig_sens(rows, name="fig_sens"):
    import matplotlib.pyplot as plt
    x = np.arange(len(rows))
    # Thursday 10/12/2026: candidates as open circles (ticks looked like error bars), larger x labels,
    # y axis slightly below 0 so markers at 0 are not cut.
    f, ax = plt.subplots(figsize=(3.35, 2.0))
    for i, r in enumerate(rows):
        lo, hi = r["feas"].min(), r["feas"].max()
        ax.plot([i, i], [lo, hi], color="#C9CFD6", lw=3.0, solid_capstyle="round", zorder=1)
        others = np.delete(r["feas"], r["v1"])
        ax.plot(np.full(len(others), i), others, ls="none", marker="o", ms=3.0, mfc="white", mec="#4A5361",
                mew=0.7, zorder=2)
    st = STYLE["HMT"]
    ax.plot(x, [r["feas"][r["v1"]] for r in rows], ls="none", marker=st["marker"], ms=4.0, color=st["color"],
            mec=st["color"], zorder=3, label="chosen by OPS-DE", clip_on=False)
    ax.plot([], [], ls="none", marker="o", ms=3.0, mfc="white", mec="#4A5361", mew=0.7, label="other candidates")
    ax.plot([], [], color="#C9CFD6", lw=3.0, label="range")
    ax.set_xticks(x, [f"{r['M']}/{r['K']}" for r in rows], rotation=90, fontsize=7)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    ax.set_ylim(-0.8, 20.8)
    ax.set_yticks(range(0, 21, 5))
    ax.set_ylabel("channels meeting\nthe minimum rate")
    ax.set_xlabel("network size $A/U$")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=3, frameon=False, columnspacing=1.2,
              handletextpad=0.5, handlelength=1.4)
    _frame(ax)
    _save(f, name)
    plt.close(f)


def base_data():
    rows = []
    for fam, M, K in sizes():
        b = np.load(os.path.join(OUT, fam, f"S1_M{M}_K{K}.npz"))
        s = np.load(os.path.join(SYS, fam, f"S1_M{M}_K{K}.npz"))
        sc = {"FULL": b["FULL|score"], "RANDOM": b["RANDOM|score"], "OPS-DE": s["OPS-DE|score"],
              "GA": s["GA|score"], "HGA": s["HGA|score"], "fresh": s["fresh_score"],
              "DE": np.load(os.path.join(RESULTS, "22_classic_de", fam, f"S1_M{M}_K{K}.npz"))["test|score"],
              "LSHADE": np.load(os.path.join(RESULTS, "23_lshade", fam, f"S1_M{M}_K{K}.npz"))["test|score"]}
        mn = {"FULL": b["FULL|rate"].min(1), "RANDOM": b["RANDOM|rate"].min(1), "OPS-DE": s["OPS-DE|rate"].min(1)}
        x, y = sc["OPS-DE"], sc["RANDOM"]
        p = float(wilcoxon(x, y).pvalue) if np.any(x != y) else 1.0
        rows.append({"M": M, "K": K, "sc": sc, "mn": mn, "p": p})
    return rows


def table(rows):
    arms = ("FULL", "RANDOM", "GA", "HGA", "OPS-DE", "fresh")
    L = ["# Simple reference points on the 20 test channels (Sunday 06/12/2026)", "",
         "FULL = every link on, full power. RANDOM = best of 6,020 random decisions. GA, HGA, OPS-DE at "
         "6,020 evaluations; fresh = full MetaDE (365,040). 'met' = channels meeting the minimum rate (of 20); "
         "'mean' = mean score (Mbps; negative = total shortfall); 'min' = smallest user rate, mean over channels.",
         "", "| A/U | met " + " / ".join(arms) + " | mean FULL | mean RANDOM | mean OPS-DE | min FULL | min RANDOM "
         "| min OPS-DE | OPS-DE vs RANDOM |", "|---|---|---|---|---|---|---|---|---|"]
    tot = {a: 0 for a in arms}
    w = [0, 0, 0]
    for r in rows:
        met = [int((r["sc"][a] > 0).sum()) for a in arms]
        for a, m in zip(arms, met):
            tot[a] += m
        d = r["sc"]["OPS-DE"].mean() - r["sc"]["RANDOM"].mean()
        v = ("win" if d > 0 else "loss") if r["p"] < 0.05 else "tie"
        w[("win", "tie", "loss").index(v)] += 1
        L.append(f"| {r['M']}/{r['K']} | {' / '.join(map(str, met))} | {r['sc']['FULL'].mean():.0f} | "
                 f"{r['sc']['RANDOM'].mean():.0f} | {r['sc']['OPS-DE'].mean():.0f} | {r['mn']['FULL'].mean():.2f} | "
                 f"{r['mn']['RANDOM'].mean():.2f} | {r['mn']['OPS-DE'].mean():.2f} | {v} (p={r['p']:.1g}) |")
    L += ["", "Total channels meeting the minimum rate (of 420): " +
          ", ".join(f"{a} {tot[a]}" for a in arms) + ".",
          f"OPS-DE vs RANDOM (Wilcoxon per size, p < 0.05): {w[0]}/{w[1]}/{w[2]} (win/tie/loss)."]
    open(os.path.join(OUT, "BASELINES.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def fig_floor_base(rows, name="fig_floor_base"):
    import matplotlib.pyplot as plt
    x = np.arange(len(rows))
    # Thursday 10/12/2026: "all links, full power" dropped from the figure (5 of 420, stated in the
    # text), wider offsets, light separators between sizes, y axis slightly below 0.
    f, ax = plt.subplots(figsize=(7.0, 1.75))
    arms = [("fresh", "Full MetaDE", STYLE["fresh"]["color"], "D", True),
            ("OPS-DE", "OPS-DE", STYLE["HMT"]["color"], STYLE["HMT"]["marker"], True),
            ("GA", "GA", STYLE["GA"]["color"], "^", True),
            ("HGA", "HGA", STYLE["HGA"]["color"], "o", False),
            ("LSHADE", "L-SHADE", STYLE["LSHADE"]["color"], STYLE["LSHADE"]["marker"], True),
            ("DE", "Original DE", STYLE["DE"]["color"], STYLE["DE"]["marker"], True)]
    # Thursday 10/12/2026: random search left out of the figure (63 of 420, stated in the text) to
    # make room for L-SHADE.
    for i in range(len(rows) - 1):
        ax.axvline(i + 0.5, color="#E6EAEE", lw=0.6, zorder=0)
    for k, (a, lab, col, mk, fill) in enumerate(arms):
        y = [int((r["sc"][a] > 0).sum()) for r in rows]
        ax.plot(x + (k - 2.5) * 0.14, y, ls="none", marker=mk, ms=3.6, mfc=col if fill else "white", mec=col,
                mew=0.9, label=lab, clip_on=False, zorder=3 + (a == "OPS-DE"))
    ax.set_xticks(x, [f"{r['M']}/{r['K']}" for r in rows], rotation=90)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    ax.set_ylim(-0.8, 20.8)
    ax.set_yticks(range(0, 21, 5))
    ax.set_ylabel("channels meeting\nthe minimum rate")
    ax.set_xlabel("network size $A/U$")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=6, frameon=False, columnspacing=1.2,
              handletextpad=0.3)
    _frame(ax)
    _save(f, name)
    plt.close(f)


def run():
    _paper_rc()
    os.makedirs(OUT, exist_ok=True)
    s = sens_data()
    fig_sens(s)
    print("| A/U | met per setting | chosen | mean per setting |")
    for r in s:
        print(f"| {r['M']}/{r['K']} | {r['feas'].tolist()} | {r['v1']} | {np.round(r['mean']).astype(int).tolist()} |")
    if len(glob.glob(os.path.join(OUT, "*", "S1_M*_K*.npz"))) == 21:
        b = base_data()
        table(b)
        fig_floor_base(b)


if __name__ == "__main__":
    run()
