"""Report_Paper - numbers, statistics and figures for the GECCO draft main5.tex
(Saturday 28/11/2026). No new optimisation runs: everything is read from the stored
results of PROGRESS §32 (14_paper_area), §27 (10_scenario_users) and §33 (15_guard_variants).

Method names in the paper:  HMT = guard V1 (lib5-src); Race = guard V0 (ablation);
Pool = guard V2 (ablation: score the whole final outer population).

Statistics per network size (20 paired channels, one run each):
    two-sided Wilcoxon signed-rank test, Holm correction over the sizes of one family
    (one family = one arm x one baseline x one scenario x one channel set),
    Vargha-Delaney A12 (probability that HMT beats the baseline on a random channel pair).
    Verdict: win / loss if the Holm-adjusted p < 0.05, the sign given by A12 vs 0.5; else tie.

    python3 -m metade.scenario.Report_Paper          # stats + figures
Writes results/16_paper/{PAPER_RESULTS.md, paper_stats.json, figs/*.pdf|png}
and copies the PDFs to <project>/figures/ for the LaTeX source.
"""

import json
import os
import shutil

import numpy as np
from scipy.stats import rankdata, spearmanr, wilcoxon

from ..demo.common import RESULTS
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV

OUT = os.path.join(RESULTS, "16_paper")
FIGS = os.path.join(OUT, "figs")
PROJECT_FIGS = os.path.abspath(os.path.join(RESULTS, "..", "..", "figures"))
PROBE = 30                                   # race length of V0 (generations)
POP = 20


# ----------------------------------------------------------------------------- statistics
def a12(x, y):
    """Vargha-Delaney A12: P(X > Y) + 0.5 P(X = Y) over all pairs."""
    x, y = np.asarray(x), np.asarray(y)
    gt = (x[:, None] > y[None, :]).mean()
    eq = (x[:, None] == y[None, :]).mean()
    return float(gt + 0.5 * eq)


def wilc(x, y):
    return float(wilcoxon(x, y).pvalue) if np.any(x != y) else 1.0


def holm(p):
    p = np.asarray(p, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, (m - r) * p[i])
        adj[i] = min(1.0, run)
    return adj


# ----------------------------------------------------------------------------- data
def cell_values(fam, M, K):
    """Per-channel final scores of every arm on the target channels (8100-8119) and on the
    new channels (8200-8219), plus horizon-mismatch measurements."""
    GV.use_family(fam)
    pk = GH.picks(M, K)
    d, v = pk["d"], pk["v"]
    nlib, j1 = pk["nlib"], pk["v1"]
    nt = len(d["fresh"])
    race = d["race"]                                           # (20, 5, 300) best so far
    tgt = v["tgt_idx"].tolist()
    target = {"HMT": race[:, j1, -1],
              "Race": race[np.arange(nt), d["lead"], -1],
              "Pool": v["tgt_curves"][tgt.index(pk["v2"][0])][:, -1],
              "GA": d["conv_GA"][:, -1], "HGA": d["conv_HGA"][:, -1], "fresh": d["fresh"]}
    h = dict(np.load(GH._path(M, K, "holdout.npz")))
    row = {int(c): r for r, c in enumerate(h["idx"])}
    cur = h["curves"]
    lead_new = cur[:nlib, :, PROBE - 1].argmax(0)
    new = {"HMT": cur[row[j1], :, -1],
           "Race": cur[lead_new, np.arange(cur.shape[1]), -1],
           "Pool": cur[row[pk["v2"][0]], :, -1],
           "GA": h["GA"], "HGA": h["HGA"]}
    # horizon mismatch on the targets: probe (30) vs final (300) ranking of the 5 library θ
    rho = []
    hit = 0
    for t in range(nt):
        a, b = race[t, :, PROBE - 1], race[t, :, -1]
        if np.ptp(a) > 0 and np.ptp(b) > 0:
            rho.append(spearmanr(a, b).correlation)
        hit += int(b[d["lead"][t]] >= b.max())
    V = v["V_src"][:nlib]                                      # (5 θ, 5 sources) at 300 generations
    src_rank = np.column_stack([rankdata(-V[:, s]) for s in range(V.shape[1])]).mean(1)
    tgt_rank = np.column_stack([rankdata(-race[t, :, -1]) for t in range(nt)]).mean(1)
    mism = {"rho_probe_final": float(np.mean(rho)) if rho else float("nan"),
            "race_hits": hit,
            "rho_src_tgt": float(spearmanr(src_rank, tgt_rank).correlation),
            "hmt_is_best_on_targets": bool(j1 == int(np.argmax(race[:, :, -1].mean(0))))}
    # convergence traces (best so far, per channel) for the figure
    ga_calls = POP * (np.arange(d["conv_GA"].shape[1]) + 2)
    one = POP * (np.arange(race.shape[2]) + 2)
    conv = {"HMT": (one, race[:, j1, :]),
            "GA": (ga_calls, np.maximum.accumulate(d["conv_GA"], axis=1)),
            "HGA": (ga_calls, np.maximum.accumulate(d["conv_HGA"], axis=1))}
    from . import Scenario_Grid as G0
    c0 = G0.guard_trace(race[0], d["lead"][0])[0]
    conv["Race"] = (c0, np.array([G0.guard_trace(race[t], d["lead"][t])[1] for t in range(nt)]))
    return target, new, mism, conv


ARMS = ("HMT", "Race", "Pool")
REFS = ("GA", "HGA", "fresh")


def build():
    res = {}
    for fam in ("floor45", "users400"):
        GV.use_family(fam)
        cells = [(M, K) for _, M, K in GV.CELLS]
        cells.sort(key=lambda c: (c[1], c[0]))
        rows = []
        for M, K in cells:
            tg, nw, mi, _ = cell_values(fam, M, K)
            rows.append({"M": M, "K": K, "target": {k: x.tolist() for k, x in tg.items()},
                         "new": {k: x.tolist() for k, x in nw.items()}, "mismatch": mi})
        # tests, Holm per family
        fams = {}
        for chan in ("target", "new"):
            for arm in ARMS:
                for ref in REFS:
                    if chan == "new" and ref == "fresh":
                        continue
                    p, A, w = [], [], []
                    for r in rows:
                        x, y = np.array(r[chan][arm]), np.array(r[chan][ref])
                        p.append(wilc(x, y))
                        A.append(a12(x, y))
                        w.append(int((x > y).sum()))
                    ph = holm(p)
                    verdict = ["win" if q < 0.05 and a > 0.5 else "loss" if q < 0.05 and a < 0.5 else "tie"
                               for q, a in zip(ph, A)]
                    fams[f"{chan}|{arm}|{ref}"] = {"p": p, "p_holm": ph.tolist(), "a12": A, "wins": w,
                                                   "verdict": verdict}
            # direct HMT vs Pool (ablation): is the larger pool worth its offline cost?
            p = [wilc(np.array(r[chan]["HMT"]), np.array(r[chan]["Pool"])) for r in rows]
            A = [a12(np.array(r[chan]["HMT"]), np.array(r[chan]["Pool"])) for r in rows]
            ph = holm(p)
            fams[f"{chan}|HMT|Pool"] = {
                "p": p, "p_holm": ph.tolist(), "a12": A,
                "same_pick": [bool(np.array_equal(r[chan]["HMT"], r[chan]["Pool"])) for r in rows],
                "verdict": ["win" if q < 0.05 and a > 0.5 else "loss" if q < 0.05 and a < 0.5 else "tie"
                            for q, a in zip(ph, A)]}
        res[fam] = {"cells": cells, "rows": rows, "tests": fams}
    return res


# ----------------------------------------------------------------------------- report
def wtl(v):
    return f"{v.count('win')}/{v.count('tie')}/{v.count('loss')}"


def report(res):
    L = ["# Paper numbers for main5.tex (Saturday 28/11/2026)", "",
         "Generated by `python3 -m metade.scenario.Report_Paper` from stored results (no new runs). "
         "HMT = guard V1, Race = guard V0, Pool = guard V2. Win/tie/loss per network size: two-sided "
         "paired Wilcoxon over 20 channels, Holm over the sizes of each family, sign from A12. "
         "GA/HGA untuned (configuration of the GECCO '24 / TAES '25 code), 8,500 calls; HMT and Pool "
         "6,020; Race 8,500; fresh MetaDE 365,040.", ""]
    for fam, R in res.items():
        T = R["tests"]
        n = len(R["cells"])
        L += [f"## {fam} ({n} sizes)", "", "### Win/tie/loss (Holm)", "",
              "| arm | channels | vs GA | vs HGA | vs fresh | median A12 vs GA | median A12 vs HGA |",
              "|---|---|---|---|---|---|---|"]
        for chan in ("target", "new"):
            for arm in ARMS:
                g, hh = T[f"{chan}|{arm}|GA"], T[f"{chan}|{arm}|HGA"]
                f = T.get(f"{chan}|{arm}|fresh")
                L.append(f"| {arm} | {chan} | {wtl(g['verdict'])} | {wtl(hh['verdict'])} | "
                         f"{wtl(f['verdict']) if f else '—'} | {np.median(g['a12']):.2f} | "
                         f"{np.median(hh['a12']):.2f} |")
        for chan in ("target", "new"):
            t = T[f"{chan}|HMT|Pool"]
            L.append(f"\nHMT vs Pool ({chan}): {wtl(t['verdict'])} (HMT's view); same θ picked in "
                     f"{sum(t['same_pick'])}/{n} sizes.")
        L += ["", "### Per size, target channels: mean score (Mbps), channels meeting the floor, "
              "HMT verdict / A12 vs GA and HGA", "",
              "| A/U | fresh | GA | HGA | Race | HMT | HMT vs GA | HMT vs HGA | HMT vs fresh (%) |",
              "|---|---|---|---|---|---|---|---|---|"]
        for i, r in enumerate(R["rows"]):
            t = {k: np.array(x) for k, x in r["target"].items()}
            ok = lambda k: f"{t[k].mean():.1f} ({(t[k] > 0).sum()})"
            g, hh = T["target|HMT|GA"], T["target|HMT|HGA"]
            L.append(f"| {r['M']}/{r['K']} | {ok('fresh')} | {ok('GA')} | {ok('HGA')} | {ok('Race')} | "
                     f"{ok('HMT')} | {g['verdict'][i]} {g['a12'][i]:.2f} | {hh['verdict'][i]} "
                     f"{hh['a12'][i]:.2f} | {100 * (t['HMT'].mean() / t['fresh'].mean() - 1):+.1f} |")
        L += ["", "### Per size, new channels: mean score, channels meeting the floor", "",
              "| A/U | GA | HGA | Race | HMT | HMT vs GA | HMT vs HGA |", "|---|---|---|---|---|---|---|"]
        for i, r in enumerate(R["rows"]):
            t = {k: np.array(x) for k, x in r["new"].items()}
            ok = lambda k: f"{t[k].mean():.1f} ({(t[k] > 0).sum()})"
            g, hh = T["new|HMT|GA"], T["new|HMT|HGA"]
            L.append(f"| {r['M']}/{r['K']} | {ok('GA')} | {ok('HGA')} | {ok('Race')} | {ok('HMT')} | "
                     f"{g['verdict'][i]} {g['a12'][i]:.2f} | {hh['verdict'][i]} {hh['a12'][i]:.2f} |")
        mi = [r["mismatch"] for r in R["rows"]]
        rp = np.array([m["rho_probe_final"] for m in mi])
        hits = np.array([m["race_hits"] for m in mi])
        rs = np.array([m["rho_src_tgt"] for m in mi])
        L += ["", "### Horizon mismatch (5 library θ, 20 target channels)", "",
              f"- Spearman, probe (gen 30) vs final (gen 300), mean per size: {np.nanmin(rp):+.2f} … "
              f"{np.nanmax(rp):+.2f}; negative in {(rp < 0).sum()}/{len(rp)}.",
              f"- Race keeps the final-best θ: mean {hits.mean():.1f}/20 (range {hits.min()}–{hits.max()}); "
              "random pick 4/20.",
              f"- Spearman source rank vs target rank at gen 300: ≥ +0.70 in {(rs >= 0.70 - 1e-9).sum()}/{len(rs)}; "
              f"min {rs.min():+.2f}.",
              f"- HMT pick is the target-best library θ in {sum(m['hmt_is_best_on_targets'] for m in mi)}/{len(mi)}.",
              ""]
        if fam == "floor45":
            for chan in ("target", "new"):
                miss = {k: sum(int((np.array(r[chan][k]) <= 0).sum()) for r in R["rows"])
                        for k in R["rows"][0][chan]}
                L.append(f"- Channels missing the floor ({chan}, of {20 * n}): "
                         + ", ".join(f"{k} {v}" for k, v in miss.items()))
            L.append("")
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "PAPER_RESULTS.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    with open(os.path.join(OUT, "paper_stats.json"), "w", encoding="utf-8") as h:
        json.dump(res, h)
    print("\n".join(L))


# ----------------------------------------------------------------------------- figures
STYLE = {  # docs/FIGURE_STYLE.md colours and markers, paper names
    "fresh": dict(label="MetaDE (fresh)", color="#0A2D5E", marker=None),
    "Race": dict(label="Race", color="#C8102E", marker="*"),
    "GA": dict(label="GA", color="#6B7583", marker="^"),
    "HGA": dict(label="HGA", color="#5B6B7C", marker="o"),
    "HMT": dict(label="HMT", color="#8B0A1E", marker="s"),
}


def _paper_rc():
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import rcParams
    rcParams.update({"font.family": "serif",
                     "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
                     "axes.linewidth": 0.6, "pdf.fonttype": 42})


def _frame(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#DCE2E8", lw=0.6)
    ax.set_axisbelow(True)


def _save(f, name):
    os.makedirs(FIGS, exist_ok=True)
    os.makedirs(PROJECT_FIGS, exist_ok=True)
    for ext in ("pdf", "png"):
        f.savefig(os.path.join(FIGS, f"{name}.{ext}"), dpi=300, facecolor="white", bbox_inches="tight",
                  pad_inches=0.02)
    shutil.copy(os.path.join(FIGS, f"{name}.pdf"), os.path.join(PROJECT_FIGS, f"{name}.pdf"))
    print("wrote", name)


def _marker(ax, x, y, arm, ms=4.5, **kw):
    st = STYLE[arm]
    ax.plot(x, y, ls="none", marker=st["marker"], ms=ms * (1.5 if st["marker"] == "*" else 1),
            mfc="white" if st["marker"] == "o" else st["color"], mec=st["color"], mew=0.9,
            label=st["label"], **kw)


def fig_mismatch(res):
    import matplotlib.pyplot as plt
    R = res["floor45"]
    lab = [f"{r['M']}/{r['K']}" for r in R["rows"]]
    x = np.arange(len(lab))
    rp = [r["mismatch"]["rho_probe_final"] for r in R["rows"]]
    rs = [r["mismatch"]["rho_src_tgt"] for r in R["rows"]]
    f, ax = plt.subplots(figsize=(3.35, 1.85))
    ax.axhline(0, color="#9AA4AE", lw=0.6)
    ax.plot(x, rs, ls="-", lw=0.9, color="#0A2D5E", marker="s", ms=3.8, mfc="#0A2D5E", mec="#0A2D5E",
            label="source vs. target, both at 300 gen.")
    ax.plot(x, rp, ls="-", lw=0.9, color="#C8102E", marker="v", ms=3.8, mfc="white", mec="#C8102E",
            label="30 gen. vs. 300 gen., same instance")
    ax.set_xticks(x, lab, rotation=90)
    ax.set_ylim(-1.05, 1.05)
    ax.set_ylabel("Spearman correlation")
    ax.set_xlabel("network size $A/U$")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.28), ncol=1, frameon=False)
    _frame(ax)
    _save(f, "fig_mismatch")
    plt.close(f)


YCAP = 60.0


def fig_gap(res, fam, name):
    """Mean score of each arm relative to fresh MetaDE, per size (target channels)."""
    import matplotlib.pyplot as plt
    R = res[fam]
    lab = [f"{r['M']}/{r['K']}" for r in R["rows"]]
    x = np.arange(len(lab))
    f, ax = plt.subplots(figsize=(3.35, 1.9 if fam == "floor45" else 1.55))
    ax.axhline(0, color=STYLE["fresh"]["color"], lw=0.9, ls="--", label=STYLE["fresh"]["label"])
    for k, arm in enumerate(("GA", "HGA", "Race", "HMT")):
        y = [100 * (np.mean(r["target"][arm]) / np.mean(r["target"]["fresh"]) - 1) for r in R["rows"]]
        y = np.array(y)
        if fam == "floor45":
            y = np.minimum(y, YCAP)                         # off-scale values sit on the top edge
        _marker(ax, x + (k - 1.5) * 0.12, y, arm, zorder=3 + (arm == "HMT"), clip_on=False)
    if fam == "floor45":
        ax.set_ylim(-105, YCAP)
    ax.set_xticks(x, lab, rotation=90 if fam == "floor45" else 0)
    ax.set_ylabel("mean score vs. fresh (%)")
    ax.set_xlabel("network size $A/U$")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=5, frameon=False, columnspacing=0.8,
              handletextpad=0.3)
    _frame(ax)
    _save(f, name)
    plt.close(f)


def fig_convergence(fam, M, K, name):
    import matplotlib.pyplot as plt
    _, _, _, conv = cell_values(fam, M, K)
    tg = cell_values(fam, M, K)[0]
    grid = np.arange(POP, 8500 + 1, POP)
    f, ax = plt.subplots(figsize=(3.35, 1.9))
    ax.axhline(tg["fresh"].mean(), color=STYLE["fresh"]["color"], lw=0.9, ls="--", label=STYLE["fresh"]["label"])
    for k, arm in enumerate(("GA", "HGA", "Race", "HMT")):
        c, Y = conv[arm]
        idx = np.searchsorted(c, grid, side="right") - 1
        m = np.full(grid.size, np.nan)
        ok = (idx >= 0) & (grid <= c[-1])
        m[ok] = Y[:, idx[ok]].mean(0)
        st = STYLE[arm]
        ax.plot(grid, m, "-", color=st["color"], lw=1.1, marker=st["marker"], markevery=(6 * k + 10, 50),
                ms=4.5 * (1.5 if st["marker"] == "*" else 1), mfc="white" if st["marker"] == "o" else st["color"],
                mec=st["color"], mew=0.8, label=st["label"])
    ax.set_xlabel("objective calls on the new instance")
    ax.set_ylabel("best score (Mbps)")
    vals = np.concatenate([conv[a][1].mean(0) for a in conv])
    lo = max(0.0, np.percentile(vals, 10)) if fam == "floor45" else np.percentile(vals, 10)
    ax.set_ylim(lo, max(vals.max(), tg["fresh"].mean()) * 1.02)
    ax.set_xlim(0, 8600)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=5, frameon=False, columnspacing=0.8,
              handletextpad=0.3, handlelength=1.6)
    _frame(ax)
    _save(f, name)
    plt.close(f)


def fig_system():
    """Schematic of the system, in the notation of main5.tex Section 3."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle
    f, ax = plt.subplots(figsize=(3.35, 2.1))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.1, 6.3)
    ax.axis("off")
    navy, grey, red, gold = "#0A2D5E", "#6B7583", "#C8102E", "#B08A2E"
    # satellite: body and two solar panels
    ax.add_patch(Rectangle((4.65, 5.5), 0.7, 0.55, fc=navy, ec=navy))
    for x0 in (3.65, 5.4):
        ax.add_patch(Rectangle((x0, 5.62), 0.95, 0.3, fc="#DCE6F2", ec=navy, lw=0.6))
    ax.text(3.5, 5.77, "satellite,\n$N$ antennas", fontsize=6.8, va="center", ha="right", color=navy)
    # ground line, APs below their labels
    ax.add_patch(Rectangle((0.1, 1.2), 9.3, 0.07, fc="#C9D1D9", ec="none"))
    aps = [1.2, 3.8, 6.4, 8.8]
    for x0 in aps:
        ax.add_patch(Polygon([[x0 - 0.22, 1.27], [x0 + 0.22, 1.27], [x0, 2.0]], fc=grey, ec=grey))
    ax.text(aps[-1] + 0.3, 1.75, "AP, $W$ antennas", fontsize=6.5, color=grey, va="center")
    users = [(0.35, 1.85), (2.3, 2.55), (2.75, 1.7), (5.05, 2.25), (7.35, 2.7), (7.95, 1.75)]
    links = [(0, 0), (1, 0), (1, 1), (2, 1), (2, -1), (3, -1), (4, -1), (4, 2), (5, 3)]
    for u, r in links:
        ux, uy = users[u]
        tx, ty, col = (5.0, 5.45, navy) if r < 0 else (aps[r], 1.85, grey)
        ax.annotate("", xy=(tx, ty), xytext=(ux, uy),
                    arrowprops=dict(arrowstyle="-|>", lw=0.8, color=col, mutation_scale=6, shrinkA=2.5, shrinkB=1))
    for x0, y0 in users:
        ax.plot(x0, y0, "o", ms=4.0, color=red, zorder=5)
    ax.text(3.55, 4.0, "$z_u=1$", fontsize=7, color=navy, ha="right")
    ax.text(1.75, 2.75, "$y_{au}=1$", fontsize=7, color=grey, ha="center")
    ax.text(7.35, 3.05, "user $u$, power $\\eta_u q_{\\max}$", fontsize=6.5, color=red, ha="center")
    # central processor with fronthaul and feeder link
    ax.add_patch(FancyBboxPatch((3.25, 0.0), 3.5, 0.55, boxstyle="round,pad=0.03", fc="#EEF2F6", ec=navy, lw=0.7))
    ax.text(5.0, 0.27, "central processor (MRC)", fontsize=6.8, ha="center", va="center", color=navy)
    for x0 in aps:
        ax.plot([x0, x0], [1.2, 0.85], color="#9AA4AE", lw=0.5)
    ax.plot([aps[0], aps[-1]], [0.85, 0.85], color="#9AA4AE", lw=0.5)
    ax.plot([5.0, 5.0], [0.85, 0.58], color="#9AA4AE", lw=0.5)
    ax.plot([6.4, 9.75, 9.75], [5.77, 5.77, 0.27], color=gold, lw=0.6, ls=(0, (3, 2)))
    ax.plot([9.75, 6.78], [0.27, 0.27], color=gold, lw=0.6, ls=(0, (3, 2)))
    ax.text(9.62, 3.3, "feeder link", fontsize=6, rotation=90, va="center", ha="right", color=gold)
    _save(f, "fig_system")
    plt.close(f)


def fig_hmt():
    """Offline / online flow of HMT."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    f, ax = plt.subplots(figsize=(3.35, 1.95))
    ax.set_xlim(0, 10)
    ax.set_ylim(0.3, 6.1)
    ax.axis("off")
    navy, red = "#0A2D5E", "#8B0A1E"

    def box(x, y, w, h, txt, ec=navy, fc="#EEF2F6", fs=6.2):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04", fc=fc, ec=ec, lw=0.7))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, color="#1B2430",
                linespacing=1.15)

    def arrow(x0, y0, x1, y1, col=navy):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", lw=0.8, color=col, mutation_scale=7, shrinkA=0, shrinkB=0))

    ax.add_patch(FancyBboxPatch((0.1, 0.95), 6.35, 5.0, boxstyle="round,pad=0.05", fc="none", ec="#9AA4AE",
                                lw=0.6, ls=(0, (3, 2))))
    ax.text(0.3, 5.6, "offline, once per network size", fontsize=6.6, color=navy, style="italic")
    box(0.35, 4.0, 2.75, 1.25, "fresh MetaDE on\neach source $\\Xi_s$")
    box(3.5, 4.0, 2.75, 1.25, "library $\\mathcal{L}$\n$=\\{\\theta^\\star_1,\\dots,\\theta^\\star_S\\}$")
    box(3.5, 1.95, 2.75, 1.5, "score each $\\theta\\in\\mathcal{L}$\non each source\nfor $G$ generations")
    box(0.35, 1.95, 2.75, 1.5, "mean rank over\nthe sources\n$\\rightarrow\\hat\\theta$")
    arrow(3.1, 4.62, 3.5, 4.62)
    arrow(4.87, 4.0, 4.87, 3.45)
    arrow(3.5, 2.7, 3.1, 2.7)
    ax.text(3.25, 1.3, "$S\\,\\Phi_{\\mathrm{MD}}+S^2 n(G+1)$ calls", fontsize=6, ha="center", color="#4A5560")
    ax.add_patch(FancyBboxPatch((6.75, 0.95), 3.15, 5.0, boxstyle="round,pad=0.05", fc="none", ec=red, lw=0.6,
                                ls=(0, (3, 2))))
    ax.text(6.95, 5.6, "online, per instance", fontsize=6.6, color=red, style="italic")
    box(7.0, 4.0, 2.65, 1.25, "new instance $\\Xi$", ec=red, fc="#F8EEF0")
    box(7.0, 1.95, 2.65, 1.5, "one DE run\nwith $\\hat\\theta$ for $G$\ngenerations", ec=red, fc="#F8EEF0")
    arrow(8.32, 4.0, 8.32, 3.45, red)
    # theta-hat handed over: from the rank box, under the offline boxes, into the DE box
    ax.plot([1.72, 1.72, 6.6, 6.6], [1.95, 1.6, 1.6, 2.7], color=red, lw=0.8)
    arrow(6.6, 2.7, 7.0, 2.7, red)
    ax.text(8.32, 1.3, "$n(G+1)$ calls", fontsize=6, ha="center", color="#4A5560")
    _save(f, "fig_hmt")
    plt.close(f)


def run():
    _paper_rc()
    res = build()
    report(res)
    fig_system()
    fig_hmt()
    fig_mismatch(res)
    fig_gap(res, "floor45", "fig_gap_floor45")
    fig_gap(res, "users400", "fig_gap_users400")
    fig_convergence("floor45", 70, 150, "fig_conv_70_150")


if __name__ == "__main__":
    run()
