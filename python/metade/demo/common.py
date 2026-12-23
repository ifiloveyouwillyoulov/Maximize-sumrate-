"""Shared setup for the demo drivers: constants, channel builder, plot style."""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ..functions import RateModel, default_topology, generate_channel

# --- system configuration, from PROGRESS.md section 2 ----------------------
PMAX = 10 ** (5 / 10)          # 3.1623 W - power_fmax from the GECCO demo
K, M, S = 10, 10, 1
N_SAT_ANT, P_AP_ANT = 100, 2
AREA_KM = 20.0

RESULTS = os.path.abspath(os.path.join(os.path.dirname(__file__),
                                       "..", "..", "results"))
# Monday 30/11/2026: METADE_INTERFERENCE=all (physical interference, see RateModel) sends
# every result of the run to its own tree, so nothing of the published model is overwritten.
if RateModel.INTERFERENCE == "all":
    RESULTS = os.path.join(RESULTS, "17_full_interference")
os.makedirs(RESULTS, exist_ok=True)

# Results are sorted into one sub-folder per experiment group (see
# results/README.md). The folder is picked from the file name, first prefix
# match wins, so writers and readers always agree.
RESULT_GROUPS = [
    ("00_slide_figures",              ("fig_",)),
    ("10_scenario_users",             ("scenario_users_",)),
    ("01_model_validation",           ("montecarlo_validation", "baseline_probe",
                                       "connection_distribution",
                                       "user_connection_details")),
    ("07_tuned_ga_hga",               ("ga_tuning_", "convergence_sumrate_tuned",
                                       "convergence_sumrate_guard5_tuned",
                                       "convergence_minrate")),
    ("06_full_pipeline_new_channels", ("full_pipeline_", "equal_channels_",
                                       "convergence_sumrate_guard5")),
    ("02_thesis_metade_convergence",  ("convergence_sumrate", "convergence_ee")),
    ("03_blind_transfer",             ("blind_transfer_", "landscape_")),
    ("04_transfer_guard_ablation",    ("transfer_guard", "guard_equal_budget")),
    ("05_paper_metade_equal_budget",  ("paper_metade",)),
    ("08_cost_and_resource",          ("compute_cost", "op_cost", "resource_proof")),
    ("09_other_objectives",           ("convergence_", "newobjectives")),
]


def result_path(filename):
    """Full path of a result file inside its group sub-folder."""
    group = next((g for g, prefixes in RESULT_GROUPS
                  if filename.startswith(prefixes)), "misc")
    folder = os.path.join(RESULTS, group)
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, filename)

# --- plot style, matching the original MATLAB figures ----------------------
STYLE = {
    "GA":     dict(color="0.45", linestyle="--", linewidth=1.8),
    "HGA":    dict(color="blue", linestyle="-",  linewidth=1.8),
    "MetaDE": dict(color="red",  linestyle="-",  linewidth=2.2),
    "IDE":    dict(color="green", linestyle="-.", linewidth=1.6),
    "SDE":    dict(color="magenta", linestyle=":", linewidth=1.6),
}


def build_channel(seed):
    """One channel realization, wrapped in its precomputed RateModel."""
    rng = np.random.default_rng(seed)
    sat, ap, ue = default_topology(S, M, K, AREA_KM, rng)
    ch = generate_channel(S, M, K, N_SAT_ANT, P_AP_ANT, sat, ap, ue,
                          power_fmax=PMAX, rng=rng)
    return RateModel(ch)


def plot_convergence(curves, ylabel, title, filename, ylim=None):
    """Reproduce the original MATLAB convergence figure style."""
    plt.figure(figsize=(8.0, 5.2))
    for name, y in curves.items():
        st = STYLE.get(name, {})
        plt.plot(np.arange(1, len(y) + 1), y, label=name, **st)
    plt.xlabel("Generation", fontsize=12)
    plt.ylabel(ylabel, fontsize=12)
    plt.title(title, fontsize=13, fontweight="bold")
    plt.grid(True, alpha=0.35)
    plt.legend(loc="lower right", framealpha=0.95)
    if ylim:
        plt.ylim(*ylim)
    plt.xlim(0, len(next(iter(curves.values()))))
    plt.tight_layout()
    path = result_path(filename)
    plt.savefig(path, dpi=160)
    plt.close()
    print(f"  saved {path}")


def save_panels(fig, path, dpi=260, names=("left", "right"), pad=0.08):
    """Also save every panel of a multi-panel figure as its own file,
    <stem>_left.png / <stem>_right.png, cropped from the same render so fonts
    and sizes match the combined figure.  Call after tight_layout."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    stem, ext = os.path.splitext(path)
    for ax, name in zip(fig.axes, names):
        bb = ax.get_tightbbox(renderer).transformed(fig.dpi_scale_trans.inverted())
        out = f"{stem}_{name}{ext}"
        fig.savefig(out, dpi=dpi, bbox_inches=bb.padded(pad),
                    facecolor="white", transparent=False)
        print("wrote", out)


def report_convergence(curves):
    """Final value and the generation that first reaches 99 % of it."""
    for name, y in curves.items():
        final = y[-1]
        reach = int(np.argmax(y >= 0.99 * final)) + 1
        print(f"  {name:7s} final = {final:12.4g}   99 % of final at generation {reach}")
