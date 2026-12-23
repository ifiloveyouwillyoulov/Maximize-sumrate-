"""Plot_FullResults - every current result as figures (Saturday 05/12/2026).

Sum-rate with the 4.5 Mbps floor. Paper 1: OPS-DE (V1) vs GA / HGA (original settings) vs full
MetaDE, every algorithm at 6,020 calls per channel (GA/HGA read at generation 300 of their
stored runs; unseen channels from Diag_EqualBudget_Unseen_01_12). Paper 2: full MetaDE vs GA /
HGA at their own budgets (365,040 vs 8,500). Both interference models.

    cd python
    python3 -m metade.scenario.Plot_FullResults collect                       # associated
    METADE_INTERFERENCE=all python3 -m metade.scenario.Plot_FullResults collect
    python3 -m metade.scenario.Plot_FullResults plot
    python3 -m metade.scenario.Plot_FullResults book        # ALL_RESULTS.pdf, captions under each figure
Writes results/19_full_results/{data_<model>.json, fig_*.pdf, fig_*.png}.
"""

import json
import os
import sys

import numpy as np
from scipy.stats import wilcoxon

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "results", "19_full_results")
FAMS = (("floor45small", "15 km²"), ("floor45", "15 km²"), ("floor45area20", "20 km²"))


def _a12(x, y):
    return float(((x[:, None] > y[None, :]).sum() + 0.5 * (x[:, None] == y[None, :]).sum()) / (len(x) * len(y)))


def _verdict(x, y):
    d = x - y
    if np.all(d == 0):
        return "tie"
    if wilcoxon(x, y).pvalue >= 0.05:
        return "tie"
    return "win" if d.sum() > 0 else "loss"


def collect():
    from ..demo.common import RESULTS
    from . import Scenario_GuardHoldout as GH
    from . import Scenario_GuardVariants as GV
    model = os.environ.get("METADE_INTERFERENCE", "associated")
    rows = []
    for fam, area in FAMS:
        GV.use_family(fam)
        for _, M, K in GV.CELLS:
            pk = GH.picks(M, K)
            d = pk["d"]
            h = dict(np.load(GH._path(M, K, "holdout.npz")))
            row = {c: i for i, c in enumerate(h["idx"].tolist())}
            u = json.load(open(os.path.join(RESULTS, "15_guard_variants", "diag_equal_budget_01_12",
                                            f"unseen_{fam}_{M}_{K}.json")))
            test = {"OPS-DE": d["race"][:, pk["v1"], -1], "GA": d["conv_GA"][:, 299],
                    "HGA": d["conv_HGA"][:, 299], "GA8500": d["conv_GA"][:, -1],
                    "HGA8500": d["conv_HGA"][:, -1], "MetaDE": d["fresh"]}
            new = {"OPS-DE": h["curves"][row[pk["v1"]], :, -1], "GA": np.array(u["GA300"]),
                   "HGA": np.array(u["HGA300"])}
            rows.append({"fam": fam, "area": area, "M": M, "K": K,
                         "test": {k: v.tolist() for k, v in test.items()},
                         "new": {k: v.tolist() for k, v in new.items()}})
    os.makedirs(OUT, exist_ok=True)
    json.dump({"model": model, "rows": rows}, open(os.path.join(OUT, f"data_{model}.json"), "w"))
    print("collected", model, len(rows), "sizes")


# ----------------------------------------------------------------------------- plotting
ST = {"MetaDE": dict(label="Full MetaDE", color="#0A2D5E", marker="D"),
      "OPS-DE": dict(label="OPS-DE", color="#8B0A1E", marker="s"),
      "GA": dict(label="GA", color="#6B7583", marker="^"),
      "HGA": dict(label="HGA", color="#5B6B7C", marker="o")}
MODEL_NAME = {"associated": "assoc", "all": "full"}


def _rc():
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import rcParams
    rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 6.5,
                     "ytick.labelsize": 7, "legend.fontsize": 7, "axes.linewidth": 0.6, "pdf.fonttype": 42})


def _frame(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#DCE2E8", lw=0.6)
    ax.set_axisbelow(True)


def _save(f, name):
    for ext in ("pdf", "png"):
        f.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=300, facecolor="white", bbox_inches="tight",
                  pad_inches=0.02)
    print("wrote", name)


def _line(ax, x, y, arm, offset=0.0):
    s = ST[arm]
    ax.plot(np.asarray(x) + offset, y, ls="none", color=s["color"], marker=s["marker"], ms=3.8,
            mfc="white" if s["marker"] == "o" else s["color"], mec=s["color"], mew=0.8, label=s["label"])


def _sizes(rows, with20=False):
    """S1-small + S1 sorted by users then APs; the 20 km² sizes last (when asked)."""
    base = sorted([r for r in rows if r["fam"] != "floor45area20"], key=lambda r: (r["K"], r["M"]))
    extra = sorted([r for r in rows if r["fam"] == "floor45area20"], key=lambda r: (r["K"], r["M"]))
    return base + (extra if with20 else [])


def _labels(rows):
    return [f'{r["M"]}/{r["K"]}' + ("*" if r["fam"] == "floor45area20" else "") for r in rows]


def _xaxis(ax, rows):
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels(_labels(rows), rotation=90)
    ax.set_xlabel("network size (APs/users)")
    ax.set_xlim(-0.6, len(rows) - 0.4)
    k = [i for i, r in enumerate(rows) if r["fam"] == "floor45area20"]
    if k:
        ax.axvline(k[0] - 0.5, color="#9AA4AE", lw=0.7, ls=(0, (3, 2)))


def _legend(ax, n):
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.42), ncol=n, frameon=True, fancybox=False,
              edgecolor="#9AA4AE", handlelength=1.6, columnspacing=1.2)


def fig_floor(data, key, arms, name, with20=True, chan="test"):
    import matplotlib.pyplot as plt
    rows = _sizes(data["rows"], with20)
    f, ax = plt.subplots(figsize=(7.0, 2.3))
    x = np.arange(len(rows))
    offs = np.linspace(-0.15, 0.15, len(arms))
    for o, arm in zip(offs, arms):
        _line(ax, x, [int((np.array(r[chan][key.get(arm, arm)]) > 0).sum()) for r in rows], arm, o)
    _frame(ax)
    _xaxis(ax, rows)
    ax.set_ylabel("channels meeting the floor (of 20)")
    ax.set_ylim(-0.8, 20.8)
    ax.set_yticks(range(0, 21, 5))
    _legend(ax, len(arms))
    _save(f, name)
    plt.close(f)


def fig_a12(data, pairs, name, with20=True, chan="test"):
    import matplotlib.pyplot as plt
    rows = _sizes(data["rows"], with20)
    f, ax = plt.subplots(figsize=(7.0, 2.3))
    x = np.arange(len(rows))
    ax.axhline(0.5, color="#9AA4AE", lw=0.8, ls=(0, (3, 2)))
    offs = np.linspace(-0.15, 0.15, len(pairs))
    for o, (a, b, style) in zip(offs, pairs):
        y = [_a12(np.array(r[chan][a]), np.array(r[chan][b])) for r in rows]
        s = dict(ST[style])
        s["label"] = f'{ST[a if a in ST else "OPS-DE"]["label"]} vs {ST[style]["label"]}'
        ax.plot(x + o, y, ls="none", color=s["color"], marker=s["marker"], ms=3.8,
                mfc="white" if s["marker"] == "o" else s["color"], mec=s["color"], mew=0.8, label=s["label"])
    _frame(ax)
    _xaxis(ax, rows)
    ax.set_ylabel("A12 (probability of being better)")
    ax.set_ylim(0, 1.02)
    _legend(ax, len(pairs))
    _save(f, name)
    plt.close(f)


def fig_gain(data, pairs, name, with20=True):
    """% sum-rate gain on the channels where both algorithms meet the floor."""
    import matplotlib.pyplot as plt
    rows = _sizes(data["rows"], with20)
    f, ax = plt.subplots(figsize=(7.0, 2.3))
    x = np.arange(len(rows))
    ax.axhline(0.0, color="#9AA4AE", lw=0.8, ls=(0, (3, 2)))
    offs = np.linspace(-0.15, 0.15, len(pairs))
    for o, (a, b, style, lab) in zip(offs, pairs):
        y = []
        for r in rows:
            p, q = np.array(r["test"][a]), np.array(r["test"][b])
            m = (p > 0) & (q > 0)
            y.append(100 * (p[m].mean() / q[m].mean() - 1) if m.sum() >= 3 else np.nan)
        s = ST[style]
        ax.plot(x + o, y, ls="none", color=s["color"], marker=s["marker"], ms=3.8,
                mfc="white" if s["marker"] == "o" else s["color"], mec=s["color"], mew=0.8, label=lab)
    _frame(ax)
    _xaxis(ax, rows)
    ax.set_ylabel("sum-rate gain (%)")
    _legend(ax, len(pairs))
    _save(f, name)
    plt.close(f)


def _wtl(rows, chan, a, b):
    v = [_verdict(np.array(r[chan][a]), np.array(r[chan][b])) for r in rows]
    return [v.count("win"), v.count("tie"), v.count("loss")]


def fig_wtl(datas, name):
    """Win/tie/loss counts over the 21 sizes (S1 + S1-small), every comparison, both models."""
    import matplotlib.pyplot as plt
    items = []
    for model in ("associated", "all"):
        d = datas[model]
        rows = _sizes(d["rows"], False)
        tag = "associated" if model == "associated" else "full interf."
        items += [(f"OPS-DE vs GA, test ({tag})", _wtl(rows, "test", "OPS-DE", "GA")),
                  (f"OPS-DE vs GA, new ({tag})", _wtl(rows, "new", "OPS-DE", "GA")),
                  (f"OPS-DE vs HGA, test ({tag})", _wtl(rows, "test", "OPS-DE", "HGA")),
                  (f"OPS-DE vs HGA, new ({tag})", _wtl(rows, "new", "OPS-DE", "HGA")),
                  (f"OPS-DE vs full MetaDE, test ({tag})", _wtl(rows, "test", "OPS-DE", "MetaDE")),
                  (f"full MetaDE vs GA, test ({tag})", _wtl(rows, "test", "MetaDE", "GA8500")),
                  (f"full MetaDE vs HGA, test ({tag})", _wtl(rows, "test", "MetaDE", "HGA8500"))]
    f, ax = plt.subplots(figsize=(7.0, 3.6))
    y = np.arange(len(items))[::-1]
    cols = (("win", "#0A2D5E", None), ("tie", "#DCE2E8", None), ("loss", "#C8102E", "////"))
    left = np.zeros(len(items))
    for k, (lab, c, hatch) in enumerate(cols):
        w = np.array([it[1][k] for it in items], float)
        keep = w > 0
        ax.barh(y[keep], w[keep], left=left[keep], color=c, edgecolor="white" if hatch is None else "#8B0A1E", hatch=hatch,
                lw=0.6, height=0.7, label=lab)
        for yi, li, wi in zip(y, left, w):
            if wi > 0:
                ax.text(li + wi / 2, yi, f"{int(wi)}", ha="center", va="center", fontsize=6.5,
                        color="white" if k != 1 else "#1B2430", fontweight="bold" if k == 2 else "normal")
        left += w
    ax.set_yticks(y)
    ax.set_yticklabels([it[0] for it in items])
    ax.set_xlim(0, 21)
    ax.set_xticks(range(0, 22, 3))
    ax.set_xlabel("number of network sizes (of 21)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=True, fancybox=False,
              edgecolor="#9AA4AE")
    _save(f, name)
    plt.close(f)


def plot():
    _rc()
    datas = {m: json.load(open(os.path.join(OUT, f"data_{m}.json"))) for m in ("associated", "all")}
    for model, d in datas.items():
        t = MODEL_NAME[model]
        # paper 1, equal budget 6,020
        fig_floor(d, {}, ("MetaDE", "OPS-DE", "GA", "HGA"), f"fig_p1_floor_test_{t}")
        fig_floor(d, {}, ("OPS-DE", "GA", "HGA"), f"fig_p1_floor_new_{t}", chan="new")
        fig_a12(d, (("OPS-DE", "GA", "GA"), ("OPS-DE", "HGA", "HGA"), ("OPS-DE", "MetaDE", "MetaDE")),
                f"fig_p1_a12_test_{t}")
        fig_gain(d, (("OPS-DE", "GA", "GA", "OPS-DE vs GA"), ("OPS-DE", "HGA", "HGA", "OPS-DE vs HGA"),
                     ("OPS-DE", "MetaDE", "MetaDE", "OPS-DE vs full MetaDE")), f"fig_p1_gain_{t}")
        # paper 2, full MetaDE vs GA / HGA at their own budgets
        fig_floor(d, {"GA": "GA8500", "HGA": "HGA8500"}, ("MetaDE", "GA", "HGA"), f"fig_p2_floor_{t}")
        fig_a12(d, (("MetaDE", "GA8500", "GA"), ("MetaDE", "HGA8500", "HGA")), f"fig_p2_a12_{t}")
        fig_gain(d, (("MetaDE", "GA8500", "GA", "full MetaDE vs GA"),
                     ("MetaDE", "HGA8500", "HGA", "full MetaDE vs HGA")), f"fig_p2_gain_{t}")
    fig_wtl(datas, "fig_wtl_all")


CAPS_A = "Mô hình nhiễu associated (GECCO '24, đang dùng trong main6)"
CAPS_S = "Cỡ có dấu * là 20 km² (sau vạch đứt); còn lại 15 km²."
BOOK = [
    ("fig_wtl_all", "Hình 0. Thắng/hoà/thua trên 21 cỡ (S1 + S1-small), Wilcoxon hai phía từng cỡ, p < 0,05. "
     "Bài 1: mọi thuật toán cùng 6.020 lượt gọi mỗi kênh. Bài 2: full MetaDE 365.040 lượt, GA/HGA 8.500 lượt. "
     "'test' = 20 kênh test, 'new' = 20 kênh chưa từng thấy."),
    ("fig_p1_floor_test_assoc", f"Hình 1. Bài 1, số kênh test đạt sàn 4,5 Mbps (trên 20), cùng 6.020 lượt "
     f"(full MetaDE 365.040). {CAPS_A}. {CAPS_S}"),
    ("fig_p1_floor_new_assoc", f"Hình 2. Bài 1, số kênh mới đạt sàn (trên 20), cùng 6.020 lượt. {CAPS_A}. {CAPS_S}"),
    ("fig_p1_a12_test_assoc", f"Hình 3. Bài 1, A12 của OPS-DE (xác suất OPS-DE tốt hơn trên một cặp kênh ngẫu "
     f"nhiên); trên 0,5 là OPS-DE tốt hơn. Kênh test. {CAPS_A}. {CAPS_S}"),
    ("fig_p1_gain_assoc", f"Hình 4. Bài 1, % tổng tốc độ OPS-DE hơn đối thủ, chỉ trên kênh cả hai cùng đạt sàn "
     f"(bỏ trống khi dưới 3 kênh như vậy). {CAPS_A}. {CAPS_S}"),
    ("fig_p1_floor_test_full", "Hình 5. Như Hình 1, mô hình nhiễu đầy đủ."),
    ("fig_p1_floor_new_full", "Hình 6. Như Hình 2, mô hình nhiễu đầy đủ."),
    ("fig_p1_a12_test_full", "Hình 7. Như Hình 3, mô hình nhiễu đầy đủ."),
    ("fig_p1_gain_full", "Hình 8. Như Hình 4, mô hình nhiễu đầy đủ."),
    ("fig_p2_floor_assoc", f"Hình 9. Bài 2, số kênh test đạt sàn: full MetaDE (365.040 lượt) so với GA/HGA cấu "
     f"hình gốc (8.500 lượt). {CAPS_A}. {CAPS_S}"),
    ("fig_p2_a12_assoc", f"Hình 10. Bài 2, A12 của full MetaDE so với GA và HGA. {CAPS_A}. {CAPS_S}"),
    ("fig_p2_gain_assoc", f"Hình 11. Bài 2, % tổng tốc độ full MetaDE hơn GA/HGA trên kênh cả hai cùng đạt sàn. "
     f"{CAPS_A}. {CAPS_S}"),
    ("fig_p2_floor_full", "Hình 12. Như Hình 9, mô hình nhiễu đầy đủ."),
    ("fig_p2_a12_full", "Hình 13. Như Hình 10, mô hình nhiễu đầy đủ."),
    ("fig_p2_gain_full", "Hình 14. Như Hình 11, mô hình nhiễu đầy đủ."),
]


def book():
    """All figures in one PDF, caption under each (captions stay outside the figures)."""
    import textwrap
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    with PdfPages(os.path.join(OUT, "ALL_RESULTS.pdf")) as pdf:
        for name, cap in BOOK:
            img = mpimg.imread(os.path.join(OUT, name + ".png"))
            hh = 0.88 * img.shape[0] / img.shape[1] * 8.27 / 11.69
            fig = plt.figure(figsize=(8.27, 11.69))
            ax = fig.add_axes([0.06, 0.95 - hh, 0.88, hh])
            ax.imshow(img)
            ax.axis("off")
            fig.text(0.06, 0.93 - hh, "\n".join(textwrap.wrap(cap, 92)), va="top", fontsize=10,
                     family="DejaVu Serif")
            pdf.savefig(fig)
            plt.close(fig)
    print("wrote ALL_RESULTS.pdf")


if __name__ == "__main__":
    {"collect": collect, "plot": plot, "book": book}[sys.argv[1]]()
