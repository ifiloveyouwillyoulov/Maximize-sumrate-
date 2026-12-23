"""Scenario_UserSweep - 1 satellite, 10 APs, K users swept up to 100.

The baseline scenario (K = 10 users on 400 km^2) is sparse. This sweep keeps
the satellite and the 10 APs fixed and loads the area with K = 10, 25, 50, 100
users, then compares the four arms on the SAME channels for every K:

    GA        default operators, values at 6,020 and 8,500 calls
    HGA       default operators, values at 6,020 and 8,500 calls
    guard k=5 5 library theta raced for 30 gen, leader continued to 300
                                                         ->   8,500 calls
    fresh     paper MetaDE from scratch                  -> 365,040 calls

Channels: 5 source realizations (seeds 7000..7004) build the theta library for
that K; 20 target realizations (seeds 7100..7119) are where every arm runs.
The seeds do not depend on K, and default_topology draws the APs first, so the
10 AP positions are identical across K and the first K users of a larger
scenario are the users of a smaller one. Only the user count changes.

Budgets match Demo_FullPipeline, so K = 10 here is directly comparable with the
existing results. The gene grows with K (D = 12 K), the budget does not.

Run one K per process; each target is checkpointed, a killed run resumes:
    python3 -m metade.scenario.Scenario_UserSweep 100 [sumrate]
    python3 -m metade.scenario.Scenario_UserSweep plot [sumrate]
Writes results/10_scenario_users/scenario_users_<obj>_K<K>.{npz,json}.
"""

import json
import os
import sys
import time

import numpy as np
from scipy.stats import wilcoxon

from ..alg import run_ga, run_hga
from ..alg.Alg_MetaDE_Paper import paper_budget, run_metade_paper
from ..alg.Alg_PDE import run_pde
from ..demo.common import (AREA_KM, M, N_SAT_ANT, P_AP_ANT, PMAX, S,
                           result_path)
from ..demo.Demo_FullPipeline import (CONSTRAINED, GENS, PAPER_CFG, POP, PROBE,
                                      paper_guard_calls)
from ..functions import (RateModel, default_topology, generate_channel,
                         make_objective, per_user_rates)

K_VALUES = (10, 25, 50, 100)
SOURCE_SEEDS = range(7000, 7005)
TARGET_SEEDS = range(7100, 7120)
N_LIB = 5
GUARD_CALLS = paper_guard_calls(N_LIB)                  # 8,500
GA_GENS = GUARD_CALLS // POP - 1                         # 424 gen -> 8,500 calls
SERVED_MBPS = 0.01                                       # a user counts as served above this


def build_channel(seed, K):
    rng = np.random.default_rng(seed)
    sat, ap, ue = default_topology(S, M, K, AREA_KM, rng)
    ch = generate_channel(S, M, K, N_SAT_ANT, P_AP_ANT, sat, ap, ue,
                          power_fmax=PMAX, rng=rng)
    return RateModel(ch)


def objective(name, rm):
    if name in CONSTRAINED:
        fn = CONSTRAINED[name]
        return lambda x: fn(x, rm, PMAX)
    return make_objective(name, rm, PMAX)


def executor(f, theta, seed, K):
    dim = K * (S + M + 1)
    init = np.random.default_rng(seed).random((POP, dim))
    gene, _, conv = run_pde(f, dim, GENS, POP, theta,
                            rng=np.random.default_rng(seed + 1),
                            init_pop=init, jitter=0.0)
    return np.maximum.accumulate(conv), gene


def _stem(name, K):
    return f"scenario_users_{name}_K{K}"


def _user_stats(gene, rm):
    r = per_user_rates(gene, rm, PMAX)
    return r.min(), (r > SERVED_MBPS).sum()


def run(K, name="sumrate"):
    t0 = time.time()
    nt = len(TARGET_SEEDS)
    ckpt = result_path(_stem(name, K) + ".npz")
    arms = ("fresh", "guard", "GA", "HGA")
    if os.path.exists(ckpt):
        d = dict(np.load(ckpt))
        print(f"=== resume K={K} {name}: {int(d['done'].sum())}/{nt} targets done ===")
    else:
        d = {"library": np.zeros((0, 6)), "done": np.zeros(nt, bool),
             "fresh": np.zeros(nt), "conv_guard": np.zeros((nt, GENS)),
             "lead": np.zeros(nt, int), "conv_GA": np.zeros((nt, GA_GENS)),
             "conv_HGA": np.zeros((nt, GA_GENS)),
             "minrate": np.zeros((len(arms), nt)), "served": np.zeros((len(arms), nt)),
             "time_s": np.zeros((len(arms), nt))}
        print(f"=== Scenario K={K} users, S={S}, M={M}, {name}, D={K * (S + M + 1)} ===")

    # --- theta library on the source channels of this K ---------------------
    lib = list(d["library"])
    for s, seed in enumerate(SOURCE_SEEDS):
        if s < len(lib):
            continue
        rm = build_channel(seed, K)
        _, _, theta = run_metade_paper(objective(name, rm), S, M, K,
                                       rng=np.random.default_rng(seed + 50),
                                       **PAPER_CFG)
        lib.append(theta)
        d["library"] = np.array(lib)
        np.savez(ckpt, **d)
        print(f"  library {s + 1}/{N_LIB}: {np.round(theta, 2)} "
              f"[{time.time() - t0:.0f}s]", flush=True)

    for t, seed in enumerate(TARGET_SEEDS):
        if d["done"][t]:
            continue
        rm = build_channel(seed, K)
        f = objective(name, rm)
        genes = {}

        ts = time.time()
        genes["fresh"], d["fresh"][t], _ = run_metade_paper(
            f, S, M, K, rng=np.random.default_rng(seed + 50), **PAPER_CFG)
        d["time_s"][0, t] = time.time() - ts

        ts = time.time()
        runs = [executor(f, th, seed + 7000, K) for th in lib]
        curves = np.stack([c for c, _ in runs])
        lead = int(np.argmax(curves[:, PROBE - 1]))
        d["lead"][t], d["conv_guard"][t] = lead, curves[lead]
        genes["guard"] = runs[lead][1]
        # the race spends only PROBE generations on the losers
        d["time_s"][1, t] = (time.time() - ts) * GUARD_CALLS / (N_LIB * POP * (GENS + 1))

        for a, alg in ((2, run_ga), (3, run_hga)):
            ts = time.time()
            genes[arms[a]], _, c = alg(f, S, M, K, GA_GENS, POP,
                                       rng=np.random.default_rng(seed + 9000 + a - 2))
            d[f"conv_{arms[a]}"][t] = np.maximum.accumulate(c)
            d["time_s"][a, t] = time.time() - ts

        for a, arm in enumerate(arms):
            d["minrate"][a, t], d["served"][a, t] = _user_stats(genes[arm], rm)
        d["done"][t] = True
        np.savez(ckpt, **d)
        print(f"  K={K} target {t + 1}/{nt}  fresh={d['fresh'][t]:.4g}  "
              f"guard={d['conv_guard'][t, -1]:.4g}  GA={d['conv_GA'][t, -1]:.4g}  "
              f"HGA={d['conv_HGA'][t, -1]:.4g}  served(fresh)={int(d['served'][0, t])}/{K} "
              f"[{time.time() - t0:.0f}s]", flush=True)

    return summarize(K, name)


def summarize(K, name="sumrate"):
    d = dict(np.load(result_path(_stem(name, K) + ".npz")))
    fresh = d["fresh"]
    vals = {
        "fresh": (fresh, paper_budget(**PAPER_CFG)),
        "guard k=5": (d["conv_guard"][:, -1], GUARD_CALLS),
        "GA @6,020": (d["conv_GA"][:, GENS - 1], POP * (GENS + 1)),
        "HGA @6,020": (d["conv_HGA"][:, GENS - 1], POP * (GENS + 1)),
        "GA @8,500": (d["conv_GA"][:, -1], GUARD_CALLS),
        "HGA @8,500": (d["conv_HGA"][:, -1], GUARD_CALLS),
    }
    arm_row = {"fresh": 0, "guard k=5": 1, "GA @8,500": 2, "HGA @8,500": 3}
    guard = vals["guard k=5"][0]
    out = {"K": K, "objective": name, "channels": len(fresh),
           "library_one_time_calls": N_LIB * paper_budget(**PAPER_CFG),
           "library_theta": d["library"].tolist(), "arms": {}}
    print(f"\n  K={K:3d}  {'arm':11s} {'mean':>9s} {'loss%':>7s} {'worst%':>7s}"
          f" {'guard W/L':>9s} {'p':>8s} {'served':>7s} {'calls':>8s}")
    for arm, (v, calls) in vals.items():
        loss = 100 * (fresh - v) / np.abs(fresh)
        st = {"mean_value": float(v.mean()), "mean_loss_vs_fresh": float(loss.mean()),
              "worst_loss_vs_fresh": float(loss.max()), "calls_per_run": int(calls)}
        if arm != "guard k=5":
            diff = guard - v
            st["guard_wins"] = int((diff > 1e-3).sum())
            st["guard_losses"] = int((diff < -1e-3).sum())
            nz = np.abs(diff) > 1e-3
            st["wilcoxon_p"] = float(wilcoxon(guard[nz], v[nz]).pvalue) if nz.sum() > 0 else 1.0
        if arm in arm_row:
            r = arm_row[arm]
            st["mean_min_user_rate"] = float(d["minrate"][r].mean())
            st["mean_served_users"] = float(d["served"][r].mean())
            st["mean_cpu_s"] = float(d["time_s"][r].mean())
        out["arms"][arm] = st
        wl = f"{st['guard_wins']}/{st['guard_losses']}" if "guard_wins" in st else "-"
        p = f"{st['wilcoxon_p']:.2g}" if "wilcoxon_p" in st else "-"
        sv = f"{st['mean_served_users']:.1f}" if "mean_served_users" in st else "-"
        print(f"         {arm:11s} {v.mean():9.2f} {loss.mean():7.3f} {loss.max():7.3f}"
              f" {wl:>9s} {p:>8s} {sv:>7s} {calls:>8,}")
    with open(result_path(_stem(name, K) + ".json"), "w", encoding="utf-8") as h:
        json.dump(out, h, indent=2)
    return out


def plot(name="sumrate"):
    import matplotlib.pyplot as plt
    from ..demo.Demo_SlideFigures import GREY, LGREY, NAVY, RED, _frame

    ks = [k for k in K_VALUES
          if os.path.exists(result_path(_stem(name, k) + ".npz"))]
    data = {k: dict(np.load(result_path(_stem(name, k) + ".npz"))) for k in ks}
    ks = [k for k in ks if data[k]["done"].all()]
    if not ks:
        print("no finished K yet")
        return
    for k in ks:
        summarize(k, name)

    f, axes = plt.subplots(1, len(ks), figsize=(4.4 * len(ks), 4.3), squeeze=False)
    for ax, k in zip(axes[0], ks):
        d = data[k]
        ref = d["fresh"][:, None]
        x_ga = POP * (np.arange(1, GA_GENS + 1) + 1)
        x_pde = POP * (np.arange(1, GENS + 1) + 1) + (N_LIB - 1) * POP * (PROBE + 1)
        x_pde[:PROBE] = N_LIB * POP * (np.arange(1, PROBE + 1) + 1)
        for key, x, col, lab in (("conv_GA", x_ga, GREY, "GA"),
                                 ("conv_HGA", x_ga, LGREY, "HGA"),
                                 ("conv_guard", x_pde, RED, "Guard k=5")):
            gap = 100 * (ref - d[key]) / np.abs(ref)
            ax.plot(x, np.clip(gap.mean(0), 1e-3, None), color=col, lw=2.2, label=lab)
        ax.axhline(1e-3, color=NAVY, ls=":", lw=1.4, label="Fresh (365,040 calls)")
        ax.set_yscale("log")
        ax.set_title(f"K = {k} users")
        ax.set_xlabel("objective calls")
        _frame(ax)
    axes[0][0].set_ylabel("mean gap to fresh MetaDE (%)")
    axes[0][-1].legend(loc="upper right", fontsize=11)
    f.tight_layout(pad=1.5)
    out = result_path(f"scenario_users_{name}_convergence.png")
    f.savefig(out, dpi=200, facecolor="white")
    print("wrote", out)

    f, ax = plt.subplots(figsize=(7.5, 4.3))
    rows = (("GA @8,500", "conv_GA", -1, GREY), ("HGA @8,500", "conv_HGA", -1, LGREY),
            ("Guard k=5", "conv_guard", -1, RED))
    w = 0.25
    for i, (lab, key, col_i, col) in enumerate(rows):
        m = [np.mean(100 * (data[k]["fresh"] - data[k][key][:, col_i])
                     / np.abs(data[k]["fresh"])) for k in ks]
        ax.bar(np.arange(len(ks)) + (i - 1) * w, m, w, color=col, label=lab)
    ax.set_xticks(np.arange(len(ks)), [f"K={k}" for k in ks])
    ax.set_ylabel("mean loss vs fresh MetaDE (%)")
    ax.legend()
    _frame(ax)
    f.tight_layout(pad=1.5)
    out = result_path(f"scenario_users_{name}_loss.png")
    f.savefig(out, dpi=200, facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "plot"
    obj = sys.argv[2] if len(sys.argv) > 2 else "sumrate"
    if arg == "plot":
        plot(obj)
    else:
        run(int(arg), obj)
