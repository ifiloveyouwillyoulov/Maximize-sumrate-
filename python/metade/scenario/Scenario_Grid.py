"""Scenario_Grid - 1 satellite, M in {10, 15} APs, K in {50, 100, 150, 200} users.

Two questions, on the SAME 20 target channels for every arm of one (M, K):

1. Sum-rate at the usual budgets: GA, HGA (6,020 and 8,500 calls), guard k=5
   (8,500 calls) and fresh paper MetaDE (365,040 calls).
2. Fresh vs guard on the call axis: to reach the same fitness, how many
   objective calls does each need?  Every improvement of the fresh run is
   logged with its call index, so calls-to-target are exact, not sampled.
   The guard's trace counts the race: during the first PROBE generations all
   5 library theta run, one generation each in turn (5 x 20 calls per race
   generation), then the leader continues alone.

Topology: APs are drawn from seed, users from seed + 1, the channel from
seed + 2. So for a given seed the first 10 APs of M = 15 are the APs of
M = 10, and the first 50 users of K = 100 are the users of K = 50.

Channels: theta library from seeds 8000..8004, targets 8100..8119.

Run one (M, K) per process; each target is checkpointed, a killed run resumes:
    python3 -m metade.scenario.Scenario_Grid 10 100
    python3 -m metade.scenario.Scenario_Grid plot   # redraw every finished scenario
Each scenario gets its own folder results/10_scenario_users/S1_M<M>_K<K>/:
    data.npz                        raw traces (checkpoint)
    summary.json                    every number below
    table.md                        algorithm comparison + calls-to-target
    fig_sumrate_algorithms.png      GA / HGA / guard / fresh sum-rate
    fig_budget_fresh_vs_guard.png   fitness against calls, fresh vs guard
The two figures are always separate files.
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
from ..demo.common import AREA_KM, N_SAT_ANT, P_AP_ANT, PMAX, RESULTS, S
from ..demo.Demo_FullPipeline import GENS, PAPER_CFG, POP, PROBE, paper_guard_calls
from ..functions import (RateModel, default_topology, generate_channel,
                         make_objective, per_user_rates)

M_VALUES = (10, 15)
K_VALUES = (50, 100, 150, 200)
ROOT = os.path.join(RESULTS, "10_scenario_users")
SERVED_MBPS = 0.01                                       # a user counts as served above this
SOURCE_SEEDS = range(8000, 8005)
TARGET_SEEDS = range(8100, 8120)
N_LIB = 5
FRESH_CALLS = paper_budget(**PAPER_CFG)                  # 365,040
GUARD_CALLS = paper_guard_calls(N_LIB)                   # 8,500
GA_GENS = GUARD_CALLS // POP - 1                         # 424 gen -> 8,500 calls
EPS = (1e-2, 1e-3, 1e-4)                                 # target (1 - eps) * fresh final
ARMS = ("fresh", "guard", "GA", "HGA")
AP_PATHLOSS = "uma_r14"            # generate_channel default; Scenario_PaperScale may switch it
PL_SUFFIX = {"uma_r14": "", "umi_2ghz": "_umi"}


def build_channel(seed, M, K):
    sat, _, _ = default_topology(S, M, K, AREA_KM, np.random.default_rng(0))
    half = AREA_KM * 1e3 / 2.0
    ap = np.random.default_rng(seed).uniform(-half, half, size=(M, 2))
    ue = np.random.default_rng(seed + 1).uniform(-half, half, size=(K, 2))
    ch = generate_channel(S, M, K, N_SAT_ANT, P_AP_ANT, sat, ap, ue,
                          power_fmax=PMAX, rng=np.random.default_rng(seed + 2),
                          ap_pathloss=AP_PATHLOSS)
    return RateModel(ch)


class Tracer:
    """Wraps an objective; logs (call index, best so far) at every improvement."""

    def __init__(self, f):
        self.f, self.n, self.best = f, 0, -np.inf
        self.calls, self.vals = [], []

    def __call__(self, x):
        v = self.f(x)
        self.n += 1
        if v > self.best:
            self.best = v
            self.calls.append(self.n)
            self.vals.append(v)
        return v


def guard_trace(curves, lead):
    """Calls and best-so-far of the guard: race interleaved, then leader alone."""
    i = np.arange(GENS)
    calls = np.where(i < PROBE, N_LIB * POP * (i + 2),
                     N_LIB * POP * (PROBE + 1) + POP * (i - PROBE + 1))
    best = np.where(i < PROBE, curves.max(axis=0), curves[lead])
    return calls, np.maximum.accumulate(best)


def calls_to(calls, vals, target):
    """First call index at which the best-so-far reaches target (inf if never)."""
    hit = np.nonzero(vals >= target)[0]
    return float(calls[hit[0]]) if hit.size else np.inf


def executor(f, theta, seed, M, K):
    dim = K * (S + M + 1)
    init = np.random.default_rng(seed).random((POP, dim))
    gene, _, conv = run_pde(f, dim, GENS, POP, theta,
                            rng=np.random.default_rng(seed + 1),
                            init_pop=init, jitter=0.0)
    return np.maximum.accumulate(conv), gene


def scenario_name(M, K):
    return f"S{S}_M{M}_K{K}{PL_SUFFIX[AP_PATHLOSS]}"


def scen_path(M, K, filename):
    """One folder per scenario: results/10_scenario_users/S1_M<M>_K<K>/."""
    folder = os.path.join(ROOT, scenario_name(M, K))
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, filename)


def run(M, K, name="sumrate"):
    t0 = time.time()
    nt = len(TARGET_SEEDS)
    ckpt = scen_path(M, K, "data.npz")
    if os.path.exists(ckpt):
        d = dict(np.load(ckpt))
        print(f"=== resume M={M} K={K}: {int(d['done'].sum())}/{nt} targets done ===")
    else:
        d = {"library": np.zeros((0, 6)), "done": np.zeros(nt, bool),
             "fresh": np.zeros(nt), "fresh_ev_calls": np.zeros(0, int),
             "fresh_ev_vals": np.zeros(0), "fresh_ev_target": np.zeros(0, int),
             "race": np.zeros((nt, N_LIB, GENS)), "lead": np.zeros(nt, int),
             "conv_GA": np.zeros((nt, GA_GENS)), "conv_HGA": np.zeros((nt, GA_GENS)),
             "minrate": np.zeros((len(ARMS), nt)), "served": np.zeros((len(ARMS), nt)),
             "time_s": np.zeros((len(ARMS), nt))}
        print(f"=== Scenario grid M={M} APs, K={K} users, D={K * (S + M + 1)} ===")

    lib = list(d["library"])
    for s, seed in enumerate(SOURCE_SEEDS):
        if s < len(lib):
            continue
        rm = build_channel(seed, M, K)
        _, _, theta = run_metade_paper(make_objective(name, rm, PMAX), S, M, K,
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
        rm = build_channel(seed, M, K)
        f = make_objective(name, rm, PMAX)
        genes = {}

        ts = time.time()
        tr = Tracer(f)
        genes["fresh"], d["fresh"][t], _ = run_metade_paper(
            tr, S, M, K, rng=np.random.default_rng(seed + 50), **PAPER_CFG)
        assert tr.n == FRESH_CALLS and np.isclose(tr.best, d["fresh"][t])
        d["time_s"][0, t] = time.time() - ts

        ts = time.time()
        runs = [executor(f, th, seed + 7000, M, K) for th in lib]
        d["race"][t] = np.stack([c for c, _ in runs])
        lead = int(np.argmax(d["race"][t][:, PROBE - 1]))
        d["lead"][t] = lead
        genes["guard"] = runs[lead][1]
        # losers only spend PROBE generations inside the guard
        d["time_s"][1, t] = (time.time() - ts) * GUARD_CALLS / (N_LIB * POP * (GENS + 1))

        for a, alg in ((2, run_ga), (3, run_hga)):
            ts = time.time()
            genes[ARMS[a]], _, c = alg(f, S, M, K, GA_GENS, POP,
                                       rng=np.random.default_rng(seed + 9000 + a - 2))
            d[f"conv_{ARMS[a]}"][t] = np.maximum.accumulate(c)
            d["time_s"][a, t] = time.time() - ts

        for a, arm in enumerate(ARMS):
            r = per_user_rates(genes[arm], rm, PMAX)
            d["minrate"][a, t], d["served"][a, t] = r.min(), (r > SERVED_MBPS).sum()
        keep = d["fresh_ev_target"] != t
        d["fresh_ev_calls"] = np.r_[d["fresh_ev_calls"][keep], tr.calls]
        d["fresh_ev_vals"] = np.r_[d["fresh_ev_vals"][keep], tr.vals]
        d["fresh_ev_target"] = np.r_[d["fresh_ev_target"][keep], np.full(len(tr.calls), t)]
        d["done"][t] = True
        np.savez(ckpt, **d)
        gc, gv = guard_trace(d["race"][t], lead)
        print(f"  M={M} K={K} target {t + 1}/{nt}  fresh={d['fresh'][t]:.5g}  "
              f"guard={gv[-1]:.5g}  GA={d['conv_GA'][t, -1]:.5g}  "
              f"HGA={d['conv_HGA'][t, -1]:.5g}  served={int(d['served'][0, t])}/{K} "
              f"[{time.time() - t0:.0f}s]", flush=True)
    return write_scenario(M, K)


def _load(M, K):
    p = scen_path(M, K, "data.npz")
    return dict(np.load(p)) if os.path.exists(p) else None


def fresh_trace(d, t):
    m = d["fresh_ev_target"] == t
    return d["fresh_ev_calls"][m].astype(float), d["fresh_ev_vals"][m]


def summarize(M, K):
    d = _load(M, K)
    nt = len(d["fresh"])
    fresh = d["fresh"]
    gtr = [guard_trace(d["race"][t], d["lead"][t]) for t in range(nt)]
    guard = np.array([v[-1] for _, v in gtr])
    vals = {"fresh": (fresh, FRESH_CALLS), "guard k=5": (guard, GUARD_CALLS),
            "GA @6,020": (d["conv_GA"][:, GENS - 1], POP * (GENS + 1)),
            "HGA @6,020": (d["conv_HGA"][:, GENS - 1], POP * (GENS + 1)),
            "GA @8,500": (d["conv_GA"][:, -1], GUARD_CALLS),
            "HGA @8,500": (d["conv_HGA"][:, -1], GUARD_CALLS)}
    row = {"fresh": 0, "guard k=5": 1, "GA @8,500": 2, "HGA @8,500": 3}
    out = {"M": M, "K": K, "channels": nt, "library_theta": d["library"].tolist(),
           "library_one_time_calls": N_LIB * FRESH_CALLS, "arms": {}, "calls_to_target": {}}
    print(f"\n  M={M} K={K}  {'arm':11s} {'mean':>9s} {'loss%':>7s} {'worst%':>7s}"
          f" {'guard W/L':>9s} {'p':>8s} {'served':>7s} {'calls':>8s}")
    for arm, (v, calls) in vals.items():
        loss = 100 * (fresh - v) / np.abs(fresh)
        st = {"mean_value": float(v.mean()), "mean_loss_vs_fresh": float(loss.mean()),
              "worst_loss_vs_fresh": float(loss.max()), "calls_per_run": int(calls)}
        if arm != "guard k=5":
            diff = guard - v
            nz = np.abs(diff) > 1e-3
            st["guard_wins"], st["guard_losses"] = int((diff > 1e-3).sum()), int((diff < -1e-3).sum())
            st["wilcoxon_p"] = float(wilcoxon(guard[nz], v[nz]).pvalue) if nz.any() else 1.0
        if arm in row:
            r = row[arm]
            st["mean_min_user_rate"] = float(d["minrate"][r].mean())
            st["mean_served_users"] = float(d["served"][r].mean())
            st["mean_cpu_s"] = float(d["time_s"][r].mean())
        out["arms"][arm] = st
        wl = f"{st['guard_wins']}/{st['guard_losses']}" if "guard_wins" in st else "-"
        p = f"{st['wilcoxon_p']:.2g}" if "wilcoxon_p" in st else "-"
        sv = f"{st['mean_served_users']:.1f}" if "mean_served_users" in st else "-"
        print(f"         {arm:11s} {v.mean():9.2f} {loss.mean():7.3f} {loss.max():7.3f}"
              f" {wl:>9s} {p:>8s} {sv:>7s} {calls:>8,}")

    print(f"  calls to reach (1-eps) x fresh final, median over {nt} channels:")
    for eps in EPS:
        cf = np.array([calls_to(*fresh_trace(d, t), fresh[t] - eps * abs(fresh[t])) for t in range(nt)])
        cg = np.array([calls_to(*gtr[t], fresh[t] - eps * abs(fresh[t])) for t in range(nt)])
        st = {"fresh_median": float(np.median(cf)), "guard_median": float(np.median(cg)),
              "fresh_solved": int(np.isfinite(cf).sum()), "guard_solved": int(np.isfinite(cg).sum()),
              "fresh_calls": cf.tolist(), "guard_calls": cg.tolist()}
        out["calls_to_target"][f"{eps:g}"] = st
        print(f"    eps={eps:g}: fresh {st['fresh_median']:>9,.0f} ({st['fresh_solved']}/{nt})"
              f"   guard {st['guard_median']:>9,.0f} ({st['guard_solved']}/{nt})"
              f"   ratio {st['fresh_median'] / st['guard_median']:.1f}x")
    with open(scen_path(M, K, "summary.json"), "w", encoding="utf-8") as h:
        json.dump(out, h, indent=2)
    return out


ALG_ROWS = (("fresh", "Fresh MetaDE"), ("guard k=5", "Guard k=5"),
            ("GA @8,500", "GA"), ("HGA @8,500", "HGA"),
            ("GA @6,020", "GA"), ("HGA @6,020", "HGA"))


def _ratio(c):
    """Fresh/guard calls-to-target ratio, or why there is none."""
    if not np.isfinite(c["guard_median"]):
        return f"guard misses ({c['guard_solved']}/{len(c['guard_calls'])} reached)"
    return f"{c['fresh_median'] / c['guard_median']:.1f}×"


def _calls(x):
    return f"{x:,.0f}" if np.isfinite(x) else "not reached"


def write_table(M, K, sm):
    nt = sm["channels"]
    L = [f"# Scenario {scenario_name(M, K)}: 1 satellite, {M} APs, {K} users",
         "",
         f"Sum-rate, {nt} target channels (seeds {TARGET_SEEDS.start}–{TARGET_SEEDS.stop - 1}), "
         f"every arm on the same channels. Guard library: {N_LIB} theta from seeds "
         f"{SOURCE_SEEDS.start}–{SOURCE_SEEDS.stop - 1}, built once for "
         f"{sm['library_one_time_calls']:,} calls.",
         "",
         "## Algorithm comparison",
         "",
         "| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) "
         "| Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for arm, label in ALG_ROWS:
        st = sm["arms"][arm]
        wl = f"{st['guard_wins']} / {st['guard_losses']}" if "guard_wins" in st else "—"
        p = f"{st['wilcoxon_p']:.2g}" if "wilcoxon_p" in st else "—"
        sv = f"{st['mean_served_users']:.1f} / {K}" if "mean_served_users" in st else "—"
        mr = f"{st['mean_min_user_rate']:.3f}" if "mean_min_user_rate" in st else "—"
        cpu = f"{st['mean_cpu_s']:.1f}" if "mean_cpu_s" in st else "—"
        b = "**" if arm == "guard k=5" else ""
        L.append(f"| {b}{label}{b} | {st['calls_per_run']:,} | {b}{st['mean_value']:.2f}{b} | "
                 f"{st['mean_loss_vs_fresh']:.3f} / {st['worst_loss_vs_fresh']:.3f} | {wl} | {p} "
                 f"| {sv} | {mr} | {cpu} |")
    L += ["",
          "Wins/losses count channels where the guard is more than 0.001 Mbps above/below. "
          "Served = users above 0.01 Mbps.",
          "",
          "## Fresh vs guard: calls needed to reach the same fitness",
          "",
          "Target = (1 − ε) × fresh final value of that channel. Calls counted up to the "
          "first time the best-so-far reaches the target. Median over channels; "
          "solved = channels where the target is reached at all.",
          "",
          "| Target | Fresh: median calls | Fresh solved | Guard: median calls | Guard solved | Fresh / guard |",
          "|---|---|---|---|---|---|"]
    for eps in EPS:
        c = sm["calls_to_target"][f"{eps:g}"]
        L.append(f"| {100 * (1 - eps):g} % | {_calls(c['fresh_median'])} | {c['fresh_solved']}/{nt} "
                 f"| {_calls(c['guard_median'])} | {c['guard_solved']}/{nt} | {_ratio(c)} |")
    L += ["",
          f"Full runs for comparison: fresh {FRESH_CALLS:,} calls, guard {GUARD_CALLS:,} calls "
          f"({FRESH_CALLS / GUARD_CALLS:.1f}×). The library cost is paid once, not per channel.",
          "",
          "Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`."]
    with open(scen_path(M, K, "table.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")


def plot_algorithms(M, K, d, sm):
    import matplotlib.pyplot as plt
    from ..demo.Demo_SlideFigures import GREY, LGREY, NAVY, RED, _frame

    gtr = [guard_trace(d["race"][t], d["lead"][t]) for t in range(len(d["fresh"]))]
    per = {"GA": d["conv_GA"][:, -1], "HGA": d["conv_HGA"][:, -1],
           "Guard k=5": np.array([v[-1] for _, v in gtr]), "Fresh MetaDE": d["fresh"]}
    calls = {"GA": GUARD_CALLS, "HGA": GUARD_CALLS, "Guard k=5": GUARD_CALLS,
             "Fresh MetaDE": FRESH_CALLS}
    cols = {"GA": GREY, "HGA": LGREY, "Guard k=5": RED, "Fresh MetaDE": NAVY}
    f, ax = plt.subplots(figsize=(7.5, 4.3))
    rng = np.random.default_rng(0)
    for i, (lab, v) in enumerate(per.items()):
        ax.bar(i, v.mean(), 0.6, color=cols[lab], alpha=0.9)
        ax.scatter(i + rng.uniform(-0.18, 0.18, v.size), v, s=12, color="black",
                   alpha=0.45, zorder=3)
        ax.text(i, v.mean(), f"{v.mean():.1f}", ha="center", va="bottom", fontsize=12)
    ax.set_xticks(range(len(per)), [f"{k}\n{calls[k]:,} calls" for k in per], fontsize=12)
    lo = min(v.min() for v in per.values())
    hi = max(v.max() for v in per.values())
    ax.set_ylim(lo - 0.08 * (hi - lo), hi + 0.08 * (hi - lo))
    ax.set_ylabel("sum-rate (Mbps)")
    ax.set_title(f"1 satellite, {M} APs, {K} users — {len(d['fresh'])} channels")
    _frame(ax)
    f.tight_layout(pad=1.5)
    out = scen_path(M, K, "fig_sumrate_algorithms.png")
    f.savefig(out, dpi=220, facecolor="white")
    plt.close(f)
    print("wrote", out)


def plot_budget(M, K, d, sm):
    import matplotlib.pyplot as plt
    from ..demo.Demo_SlideFigures import GREY, NAVY, RED, _frame

    nt = len(d["fresh"])
    grid = np.unique(np.round(np.geomspace(20, FRESH_CALLS, 500)).astype(int))
    f, ax = plt.subplots(figsize=(7.5, 4.3))
    for lab, col, tr, stop in (
            ("Fresh MetaDE", NAVY, lambda t: fresh_trace(d, t), FRESH_CALLS),
            ("Guard k=5", RED, lambda t: guard_trace(d["race"][t], d["lead"][t]), GUARD_CALLS)):
        rel = np.full((nt, grid.size), np.nan)
        for t in range(nt):
            c, v = tr(t)
            idx = np.searchsorted(c, grid, side="right") - 1
            ok = (idx >= 0) & (grid <= stop)
            rel[t, ok] = 100 * v[idx[ok]] / d["fresh"][t]
        ax.plot(grid, np.nanmedian(rel, axis=0), color=col, lw=2.4, label=lab)
    c = sm["calls_to_target"]["0.001"]
    ax.axhline(99.9, color=GREY, ls="--", lw=0.9)
    for key, col in (("fresh_median", NAVY), ("guard_median", RED)):
        if np.isfinite(c[key]):
            ax.axvline(c[key], color=col, ls=":", lw=1.4)
            ax.plot(c[key], 99.9, "o", color=col, ms=7, zorder=4)
    if np.isfinite(c["guard_median"]):
        note = (f"same 99.9 % fitness:\nguard {c['guard_median']:,.0f} calls\n"
                f"fresh {c['fresh_median']:,.0f} calls\n"
                f"→ {c['fresh_median'] / c['guard_median']:.0f}× fewer")
    else:
        note = (f"99.9 % of fresh: guard reaches it on\n{c['guard_solved']}/{len(c['guard_calls'])} "
                f"channels within {GUARD_CALLS:,} calls;\nfresh median {c['fresh_median']:,.0f} calls")
    ax.annotate(note,
                xy=(0.03, 0.05), xycoords="axes fraction", fontsize=11)
    ax.set_xscale("log")
    ax.set_ylim(min(97, np.nanmin(ax.lines[1].get_ydata()) - 0.5), 100.4)
    ax.set_xlabel("objective calls (log)")
    ax.set_ylabel("best so far, % of fresh final (median)")
    ax.set_title(f"1 satellite, {M} APs, {K} users")
    ax.legend(loc="lower right")
    _frame(ax)
    f.tight_layout(pad=1.5)
    out = scen_path(M, K, "fig_budget_fresh_vs_guard.png")
    f.savefig(out, dpi=220, facecolor="white")
    plt.close(f)
    print("wrote", out)


def write_scenario(M, K):
    d = _load(M, K)
    if d is None or not d["done"].all():
        return None
    sm = summarize(M, K)
    write_table(M, K, sm)
    plot_algorithms(M, K, d, sm)
    plot_budget(M, K, d, sm)
    return sm


def write_overview():
    """One table over every finished scenario. Figures stay per scenario."""
    rows = []
    for name in sorted(os.listdir(ROOT)) if os.path.isdir(ROOT) else []:
        p = os.path.join(ROOT, name, "summary.json")
        if name.startswith("S") and os.path.exists(p):
            with open(p, encoding="utf-8") as h:
                rows.append(json.load(h))
    rows.sort(key=lambda r: (r["M"], r["K"]))
    L = ["# Scenario overview — 1 satellite, sum-rate", "",
         "Mean sum-rate (Mbps) over 20 channels; GA/HGA/guard at 8,500 calls, fresh at 365,040. "
         "Last two columns: median calls to reach 99.9 % of the fresh final value.", "",
         "| Scenario | GA | HGA | Guard k=5 | Fresh | Guard vs GA p | Guard vs HGA p "
         "| Calls to 99.9 %: fresh | guard | ratio |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        a, c = r["arms"], r["calls_to_target"]["0.001"]
        L.append(f"| [{scenario_name(r['M'], r['K'])}]({scenario_name(r['M'], r['K'])}/table.md) "
                 f"| {a['GA @8,500']['mean_value']:.2f} | {a['HGA @8,500']['mean_value']:.2f} "
                 f"| **{a['guard k=5']['mean_value']:.2f}** | {a['fresh']['mean_value']:.2f} "
                 f"| {a['GA @8,500']['wilcoxon_p']:.2g} | {a['HGA @8,500']['wilcoxon_p']:.2g} "
                 f"| {_calls(c['fresh_median'])} | {_calls(c['guard_median'])} "
                 f"| {_ratio(c)} |")
    with open(os.path.join(ROOT, "OVERVIEW.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("wrote", os.path.join(ROOT, "OVERVIEW.md"))


def plot():
    for m in M_VALUES:
        for k in (10, 25) + K_VALUES:
            write_scenario(m, k)
    write_overview()


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "plot":
        plot()
    else:
        run(int(sys.argv[1]), int(sys.argv[2]))
        write_overview()
