"""Report_Paper - numbers, statistics and figures for the GECCO draft main6.tex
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
# Saturday 05/12/2026 (user): GA/HGA compared at the same 6,020 calls per channel as OPS-DE,
# i.e. their best-so-far after generation 300 (index 299) of the stored 424-generation runs.
EQ_GEN = 299
FIGS = os.path.join(OUT, "figs")
PROJECT_FIGS = os.path.abspath(os.path.join(RESULTS, "..", "..", "figures"))
if os.path.basename(RESULTS) == "17_full_interference":     # 30/11/2026: never touch the paper's figures
    PROJECT_FIGS = os.path.join(OUT, "figures_copy")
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
              "GA": d["conv_GA"][:, EQ_GEN], "HGA": d["conv_HGA"][:, EQ_GEN], "fresh": d["fresh"]}
    h = dict(np.load(GH._path(M, K, "holdout.npz")))
    row = {int(c): r for r, c in enumerate(h["idx"])}
    cur = h["curves"]
    lead_new = cur[:nlib, :, PROBE - 1].argmax(0)
    new = {"HMT": cur[row[j1], :, -1],
           "Race": cur[lead_new, np.arange(cur.shape[1]), -1],
           "Pool": cur[row[pk["v2"][0]], :, -1],
           "GA": h["GA"], "HGA": h["HGA"]}
    eq = os.path.join(RESULTS, "15_guard_variants", "diag_equal_budget_01_12", f"unseen_{fam}_{M}_{K}.json")
    if os.path.exists(eq):                     # equal budget (6,020 calls) on the new channels too
        u = json.load(open(eq))
        assert np.allclose(u["GA424"], h["GA"]) and np.allclose(u["HGA424"], h["HGA"])
        new["GA"], new["HGA"] = np.array(u["GA300"]), np.array(u["HGA300"])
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


def verdicts(p, A, alpha=0.05):
    """win / tie / loss per size: p < alpha, direction from A12. Since Monday 30/11/2026 the
    paper uses the per-size Wilcoxon p without correction ("verdict"); the Holm-corrected
    verdict is kept as "verdict_holm" for reference."""
    return ["win" if q < alpha and a > 0.5 else "loss" if q < alpha and a < 0.5 else "tie"
            for q, a in zip(p, A)]
REFS = ("GA", "HGA", "fresh")


def build():
    res = {}
    for fam in ("floor45", "users400", "floor45small", "floor45area20"):   # small 29/11, area20 30/11: own Holm families
        GV.use_family(fam)
        cells = [(M, K) for _, M, K in GV.CELLS]
        if not all(os.path.exists(GH._path(M, K, "holdout.npz")) for M, K in cells):
            print(f"  ({fam}: not all cells finished, skipped)")
            continue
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
                    fams[f"{chan}|{arm}|{ref}"] = {"p": p, "p_holm": ph.tolist(), "a12": A, "wins": w,
                                                   "verdict": verdicts(p, A),
                                                   "verdict_holm": verdicts(ph, A)}
            # direct HMT vs Pool (ablation): is the larger pool worth its offline cost?
            p = [wilc(np.array(r[chan]["HMT"]), np.array(r[chan]["Pool"])) for r in rows]
            A = [a12(np.array(r[chan]["HMT"]), np.array(r[chan]["Pool"])) for r in rows]
            ph = holm(p)
            fams[f"{chan}|HMT|Pool"] = {
                "p": p, "p_holm": ph.tolist(), "a12": A,
                "same_pick": [bool(np.array_equal(r[chan]["HMT"], r[chan]["Pool"])) for r in rows],
                "verdict": verdicts(p, A), "verdict_holm": verdicts(ph, A)}
        res[fam] = {"cells": cells, "rows": rows, "tests": fams}
    return res


# ----------------------------------------------------------------------------- report
def wtl(v):
    return f"{v.count('win')}/{v.count('tie')}/{v.count('loss')}"


def report(res):
    L = ["# Paper numbers for main6.tex (Saturday 28/11/2026; per-size Wilcoxon without correction from Monday 30/11/2026)", "",
         "Generated by `python3 -m metade.scenario.Report_Paper` from stored results (no new runs). "
         "HMT = guard V1, Race = guard V0, Pool = guard V2. Win/tie/loss per network size: two-sided "
         "paired Wilcoxon over 20 channels, p < 0.05 per size without correction (main6 from 30/11/2026), sign from A12; the Holm-corrected counts follow each table for reference. "
         "GA/HGA untuned (configuration of the GECCO '24 / TAES '25 code), read at 6,020 calls (generation "
         "300 of their runs; since 05/12/2026, before: 8,500); HMT and Pool 6,020; Race 8,500; fresh MetaDE "
         "365,040. users400 new channels: GA/HGA still at 8,500 (no equal-budget rerun).", ""]
    for fam, R in res.items():
        T = R["tests"]
        n = len(R["cells"])
        L += [f"## {fam} ({n} sizes)" + (" — not in the paper (no floor), since 30/11/2026" if fam == "users400" else ""),
              "", "### Win/tie/loss (Wilcoxon p < 0.05 per size, no correction)", "",
              "| arm | channels | vs GA | vs HGA | vs fresh | median A12 vs GA | median A12 vs HGA |",
              "|---|---|---|---|---|---|---|"]
        for chan in ("target", "new"):
            for arm in ARMS:
                g, hh = T[f"{chan}|{arm}|GA"], T[f"{chan}|{arm}|HGA"]
                f = T.get(f"{chan}|{arm}|fresh")
                L.append(f"| {arm} | {chan} | {wtl(g['verdict'])} | {wtl(hh['verdict'])} | "
                         f"{wtl(f['verdict']) if f else '—'} | {np.median(g['a12']):.2f} | "
                         f"{np.median(hh['a12']):.2f} |")
        L += ["", "Same with Holm correction over the sizes of the family (reference):", "",
              "| arm | channels | vs GA | vs HGA | vs fresh |", "|---|---|---|---|---|"]
        for chan in ("target", "new"):
            for arm in ARMS:
                g, hh = T[f"{chan}|{arm}|GA"], T[f"{chan}|{arm}|HGA"]
                f = T.get(f"{chan}|{arm}|fresh")
                L.append(f"| {arm} | {chan} | {wtl(g['verdict_holm'])} | {wtl(hh['verdict_holm'])} | "
                         f"{wtl(f['verdict_holm']) if f else '—'} |")
        for chan in ("target", "new"):
            t = T[f"{chan}|HMT|Pool"]
            L.append(f"\nHMT vs Pool ({chan}): {wtl(t['verdict'])} (HMT's view; Holm "
                     f"{wtl(t['verdict_holm'])}); same θ picked in {sum(t['same_pick'])}/{n} sizes.")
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
        if fam.startswith("floor45"):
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
    "fresh": dict(label="Full MetaDE", color="#0A2D5E", marker=None),
    "Race": dict(label="Short-run pick", color="#C8102E", marker="*"),
    "GA": dict(label="GA", color="#6B7583", marker="^"),
    "HGA": dict(label="HGA", color="#5B6B7C", marker="o"),
    "HMT": dict(label="OPS-DE", color="#8B0A1E", marker="s"),
    # Thursday 10/12/2026: original DE (DE/rand/1/bin, F 0.5, CR 0.9), results/22_classic_de
    "DE": dict(label="Original DE", color="#7B3FA0", marker="v"),
    # Thursday 10/12/2026: L-SHADE (population 20 -> 4), results/23_lshade
    "LSHADE": dict(label="L-SHADE", color="#E07B00", marker="p"),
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
    # Thursday 10/12/2026: dark grey instead of navy (navy = full MetaDE in the other figures);
    # red stays the colour of Short-run pick, which uses short runs.
    ax.plot(x, rs, ls="-", lw=0.9, color="#2B3440", marker="s", ms=3.8, mfc="#2B3440", mec="#2B3440",
            label="training vs. test channels")
    ax.plot(x, rp, ls="-", lw=0.9, color="#C8102E", marker="v", ms=3.8, mfc="white", mec="#C8102E",
            label="short vs. long runs")
    ax.set_xticks(x, lab, rotation=90)
    ax.set_ylim(-1.05, 1.05)
    ax.set_ylabel("Spearman correlation")
    ax.set_xlabel("network size $A/U$")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2, frameon=False)
    _frame(ax)
    _save(f, "fig_mismatch")
    plt.close(f)


YCAP = 60.0


def fig_floor(res, name="fig_floor"):
    """Channels meeting the floor (of 20 test channels) per size, S1-small + S1, all arms at
    6,020 calls except full MetaDE (365,040). Two-column figure (05/12/2026, replaces fig_gap)."""
    import matplotlib.pyplot as plt
    rows = sorted(res["floor45small"]["rows"] + res["floor45"]["rows"], key=lambda r: (r["K"], r["M"]))
    lab = [f"{r['M']}/{r['K']}" for r in rows]
    x = np.arange(len(rows))
    f, ax = plt.subplots(figsize=(7.0, 1.75))
    arms = ("fresh", "HMT", "GA", "HGA")
    for k, arm in enumerate(arms):
        y = [int((np.asarray(r["target"][arm]) > 0).sum()) for r in rows]
        st = STYLE[arm]
        mk = st["marker"] or "D"
        ax.plot(x + (k - 1.5) * 0.14, y, ls="none", marker=mk, ms=4.2 if mk != "D" else 3.6,
                mfc="white" if mk == "o" else st["color"], mec=st["color"], mew=0.9, label=st["label"],
                zorder=3 + (arm == "HMT"), clip_on=False)
    ax.set_xticks(x, lab, rotation=90)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    ax.set_ylim(0, 20)
    ax.set_yticks(range(0, 21, 5))
    ax.set_ylabel("channels meeting\nthe minimum rate")
    ax.set_xlabel("network size $A/U$")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=4, frameon=False, columnspacing=1.2,
              handletextpad=0.3)
    _frame(ax)
    _save(f, name)
    plt.close(f)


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
    ax.set_ylabel("mean score vs. full MetaDE (%)")
    ax.set_xlabel("network size $A/U$")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.3), ncol=3, frameon=False, columnspacing=0.8,
              handletextpad=0.3)
    _frame(ax)
    _save(f, name)
    plt.close(f)


def fig_conv6(name="fig_conv6"):
    """Convergence at six sizes (05/12/2026): mean best score over the 20 test channels versus
    evaluations, every method up to the same 6,020; dashed: final mean of full MetaDE."""
    import matplotlib.pyplot as plt
    cells = (("floor45small", 5, 5), ("floor45", 10, 10), ("floor45", 30, 30),
             ("floor45", 70, 70), ("floor45", 70, 150), ("floor45", 100, 300))
    grid = np.arange(POP, 6020 + 1, POP)
    f, axs = plt.subplots(2, 3, figsize=(7.0, 3.3))
    for i, ((fam, M, K), ax) in enumerate(zip(cells, axs.ravel())):
        tg, _, _, conv = cell_values(fam, M, K)
        de = np.load(os.path.join(RESULTS, "22_classic_de", fam, f"S1_M{M}_K{K}.npz"))["test|conv"]
        conv["DE"] = (POP * (np.arange(de.shape[1]) + 2), np.maximum.accumulate(de, axis=1))
        ls = np.load(os.path.join(RESULTS, "23_lshade", fam, f"S1_M{M}_K{K}.npz"))["test|conv"]
        conv["LSHADE"] = (POP * (np.arange(ls.shape[1]) + 1), ls)
        ax.axhline(tg["fresh"].mean(), color=STYLE["fresh"]["color"], lw=0.9, ls="--",
                   label=STYLE["fresh"]["label"])
        means = []
        for k, arm in enumerate(("DE", "LSHADE", "GA", "HGA", "HMT")):
            c, Y = conv[arm]
            idx = np.searchsorted(c, grid, side="right") - 1
            m = np.full(grid.size, np.nan)
            ok = idx >= 0
            m[ok] = Y[:, idx[ok]].mean(0)
            means.append(m)
            st = STYLE[arm]
            ax.plot(grid, m, "-", color=st["color"], lw=1.0, marker=st["marker"], markevery=(8 * k + 6, 45),
                    ms=3.8, mfc="white" if st["marker"] == "o" else st["color"], mec=st["color"], mew=0.7,
                    label=st["label"])
        allm = np.concatenate(means)
        top = max(np.nanmax(allm), tg["fresh"].mean())
        lo = min(np.nanmin(m[grid >= 1000]) for m in means)
        ax.set_ylim(lo - 0.05 * (top - lo), top + 0.05 * (top - lo))
        ax.set_xlim(0, 6100)
        ax.set_xticks([0, 2000, 4000, 6000])
        ax.set_title(f"({'abcdef'[i]}) $A/U$ = {M}/{K}", fontsize=7.5, pad=3)
        if i >= 3:
            ax.set_xlabel("evaluations")
        if i % 3 == 0:
            ax.set_ylabel("best score (Mbps)")
        _frame(ax)
    h, l = axs[0, 0].get_legend_handles_labels()
    order = [l.index(x) for x in ("Full MetaDE", "OPS-DE", "GA", "HGA", "L-SHADE", "Original DE")]
    f.legend([h[j] for j in order], [l[j] for j in order], loc="upper center", ncol=6, frameon=False,
             bbox_to_anchor=(0.5, 1.03), columnspacing=1.4, handlelength=2.0)
    f.tight_layout(rect=(0, 0, 1, 0.95), h_pad=0.6, w_pad=0.8)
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
    ax.set_xlabel("objective evaluations")
    ax.set_ylabel("best score (Mbps)")
    vals = np.concatenate([conv[a][1].mean(0) for a in conv])
    lo = max(0.0, np.percentile(vals, 10)) if fam == "floor45" else np.percentile(vals, 10)
    ax.set_ylim(lo, max(vals.max(), tg["fresh"].mean()) * 1.02)
    ax.set_xlim(0, 8600)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=3, frameon=False, columnspacing=0.8,
              handletextpad=0.3, handlelength=1.6)
    _frame(ax)
    _save(f, name)
    plt.close(f)


def fig_system():
    """Schematic of the system, in the notation of main6.tex Section 3."""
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
    ax.text(3.5, 5.77, "satellite", fontsize=6.8, va="center", ha="right", color=navy)
    # ground line, APs below their labels
    ax.add_patch(Rectangle((0.1, 1.2), 9.3, 0.07, fc="#C9D1D9", ec="none"))
    aps = [1.2, 3.8, 6.4, 8.8]
    for x0 in aps:
        ax.add_patch(Polygon([[x0 - 0.22, 1.27], [x0 + 0.22, 1.27], [x0, 2.0]], fc=grey, ec=grey))
    ax.text(aps[-1] + 0.3, 1.75, "AP", fontsize=6.5, color=grey, va="center")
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
    ax.text(7.35, 3.05, "user $u$", fontsize=6.5, color=red, ha="center")
    # central processor with fronthaul and feeder link
    ax.add_patch(FancyBboxPatch((3.0, 0.0), 4.0, 0.55, boxstyle="round,pad=0.03", fc="#EEF2F6", ec=navy, lw=0.7))
    ax.text(5.0, 0.27, "central processor", fontsize=6.8, ha="center", va="center", color=navy)
    for x0 in aps:
        ax.plot([x0, x0], [1.2, 0.85], color="#9AA4AE", lw=0.5)
    ax.plot([aps[0], aps[-1]], [0.85, 0.85], color="#9AA4AE", lw=0.5)
    ax.plot([5.0, 5.0], [0.85, 0.58], color="#9AA4AE", lw=0.5)
    ax.plot([6.4, 9.75, 9.75], [5.77, 5.77, 0.27], color=gold, lw=0.6, ls=(0, (3, 2)))
    ax.plot([9.75, 7.03], [0.27, 0.27], color=gold, lw=0.6, ls=(0, (3, 2)))
    ax.text(9.62, 3.3, "feeder link", fontsize=6, rotation=90, va="center", ha="right", color=gold)
    _save(f, "fig_system")
    plt.close(f)


def fig_hmt():
    """OPS-DE as a flowchart with the ISO 5807 symbols (Thursday 10/12/2026): terminator = oval
    (start/end), data = parallelogram (input/output), process = rectangle, predefined process =
    rectangle with double side lines (an existing algorithm: MetaDE, DE), decision = diamond,
    flow lines = arrows. Called HMT / guard V1 in the logs."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle
    f, ax = plt.subplots(figsize=(3.35, 2.3))
    ax.set_xlim(0, 33.5)
    ax.set_ylim(1.3, 24.3)
    ax.set_aspect("equal")
    ax.axis("off")
    navy, red, ink = "#0A2D5E", "#8B0A1E", "#1B2430"
    fills = {navy: "#EEF2F6", red: "#F8EEF0"}
    fs = 6.3

    def text(x, y, t):
        ax.text(x, y, t, ha="center", va="center", fontsize=fs, color=ink, linespacing=1.15)

    def terminal(x, y, w, h, t, ec):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={h / 2}",
                                    fc=fills[ec], ec=ec, lw=0.7))
        text(x, y, t)

    def data(x, y, w, h, t, ec, k=1.0):
        ax.add_patch(Polygon([(x - w / 2 + k, y + h / 2), (x + w / 2 + k, y + h / 2), (x + w / 2 - k, y - h / 2),
                              (x - w / 2 - k, y - h / 2)], closed=True, fc=fills[ec], ec=ec, lw=0.7))
        text(x, y, t)

    def process(x, y, w, h, t, ec, predefined=False):
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=fills[ec], ec=ec, lw=0.7))
        if predefined:
            for dx in (-w / 2 + 0.7, w / 2 - 0.7):
                ax.plot([x + dx, x + dx], [y - h / 2, y + h / 2], color=ec, lw=0.7)
        text(x, y, t)

    def decision(x, y, w, h, t, ec):
        ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)], closed=True,
                             fc=fills[ec], ec=ec, lw=0.7))
        text(x, y, t)

    def line(pts, col, head=True):
        xs, ys = zip(*pts)
        if len(pts) > 2:
            ax.plot(xs[:-1], ys[:-1], color=col, lw=0.75, solid_capstyle="butt")
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>" if head else "-", lw=0.75, color=col, mutation_scale=6,
                                    shrinkA=0, shrinkB=0))

    # groups
    ax.add_patch(FancyBboxPatch((0.4, 2.9), 16.9, 21.1, boxstyle="round,pad=0,rounding_size=0.6", fc="none",
                                ec="#9AA4AE", lw=0.6, ls=(0, (3, 2))))
    ax.text(0.9, 23.2, "once per network size", fontsize=6.4, color=navy, style="italic", va="center")
    ax.add_patch(FancyBboxPatch((18.7, 1.5), 14.4, 22.5, boxstyle="round,pad=0,rounding_size=0.6", fc="none",
                                ec=red, lw=0.6, ls=(0, (3, 2))))
    ax.text(19.2, 23.2, "each new channel", fontsize=6.4, color=red, style="italic", va="center")

    # selection, once per network size (left)
    cx = 8.85
    terminal(cx, 20.9, 7.0, 2.0, "start", navy)
    data(cx, 17.3, 13.0, 3.0, "training channels\n$\\Xi_1,\\dots,\\Xi_S$", navy)
    process(cx, 13.4, 15.0, 3.0, "$\\theta^\\star_s \\leftarrow$ MetaDE$(\\Xi_s)$\nfor $s = 1,\\dots,S$", navy,
            predefined=True)
    process(cx, 9.3, 15.0, 3.4, "$v_s(\\theta^\\star_j) \\leftarrow$ DE$(\\theta^\\star_j, \\Xi_s, \\mathcal{P}_s, G)$\n"
            "for all $s$ and $j$", navy, predefined=True)
    process(cx, 5.0, 15.0, 3.4, "$\\hat\\theta \\leftarrow$ candidate with the\nbest average rank", navy)
    for y0, y1 in ((19.9, 18.8), (15.8, 14.9), (11.9, 11.0), (7.6, 6.7)):
        line([(cx, y0), (cx, y1)], navy)

    # each new channel (right)
    rx, wd, wp, wq = 25.3, 9.6, 12.0, 10.0
    data(rx, 20.2, wd, 2.6, "new channel $\\Xi$", red)
    process(rx, 16.3, wp, 3.0, "DE$(\\hat\\theta, \\Xi, \\mathcal{P}, G)$\nrandom $\\mathcal{P}$", red, predefined=True)
    data(rx, 12.4, wd, 2.8, "best solution\nfor $\\Xi$", red)
    decision(rx, 7.9, wq, 4.2, "another\nchannel?", red)
    terminal(rx, 3.3, 6.0, 1.9, "end", red)
    for y0, y1 in ((18.9, 17.8), (14.8, 13.8), (11.0, 10.0)):
        line([(rx, y0), (rx, y1)], red)
    line([(rx, 5.8), (rx, 4.25)], red)
    ax.text(rx + 0.5, 5.05, "no", fontsize=6.0, color=ink, va="center")
    line([(rx + wq / 2, 7.9), (32.3, 7.9), (32.3, 20.2), (rx + wd / 2 + 0.15, 20.2)], red)
    ax.text(rx + wq / 2 + 0.3, 8.55, "yes", fontsize=6.0, color=ink, va="center")
    # theta-hat handed over
    line([(cx + 7.5, 5.0), (18.0, 5.0), (18.0, 20.2), (rx - wd / 2 - 0.15, 20.2)], red)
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
    fig_floor(res)
    fig_conv6()
    fig_gap(res, "users400", "fig_gap_users400")
    fig_convergence("floor45", 70, 150, "fig_conv_70_150")


if __name__ == "__main__":
    run()
