"""Scenario_GridScaled - the Scenario_Grid comparison with generations scaled to
the gene length.

At a fixed 300 generations the guard is cut off while still climbing once
K >= 50 (the gene is 10x longer at K = 100). Here the Executor budget grows
linearly with the number of association bits, anchored at the baseline
scenario (1 sat, 10 APs, 10 users: K(S+M) = 110 bits, 300 generations):

    G     = round(300 * K(S+M) / 110)
    probe = round(0.1 * G)                 (30 of 300 in the baseline)
    guard calls = 5 * 20 * (probe + 1) + 20 * (G - probe)
    GA / HGA get exactly the guard's calls.

Fresh paper MetaDE stays at its 365,040 calls and is read, with its call
trace and the theta library, from the Scenario_Grid run of the same scenario
(same channels, same seeds) - nothing of it is recomputed.

The race is run as it would be deployed: every library theta for `probe`
generations, then only the leader continues. Because the seeds match, the
first PROBE_OLD generations of each race curve must equal the Scenario_Grid
race exactly; that is asserted.

    python3 -m metade.scenario.Scenario_GridScaled 10 100
    python3 -m metade.scenario.Scenario_GridScaled plot
Writes results/10_scenario_users/S1_M<M>_K<K>/scaled_generations/:
    data.npz  summary.json  table.md
    fig_sumrate_algorithms.png  fig_budget_fresh_vs_guard.png   (separate files)
"""

import json
import os
import sys
import time

import numpy as np
from scipy.stats import wilcoxon

from ..alg import run_ga, run_hga
from ..alg.Alg_PDE import run_pde
from ..demo.common import PMAX, S
from ..functions import make_objective, per_user_rates
from ..functions.decode import decode
from . import Scenario_Grid as G0
from .Scenario_Grid import (FRESH_CALLS, N_LIB, POP, ROOT, SERVED_MBPS,
                            TARGET_SEEDS, build_channel, calls_to, fresh_trace,
                            scenario_name)

BASE_BITS, BASE_GENS = 110, 300
EPS = (1e-2, 1e-3, 1e-4)
SCENARIOS = [(10, k) for k in (25, 50, 100, 150, 200)] + [(15, k) for k in (50, 100, 150, 200)]
ARMS = ("guard", "GA", "HGA")
MIX = ("sat only", "AP only", "both", "not served")


def link_mix(gene, rates, M, K):
    """Share of users by how they are served (users below SERVED_MBPS count as not served)."""
    A, _ = decode(gene, S, M, K, PMAX)
    on = rates > SERVED_MBPS
    sat, ap = A[:, :S].any(axis=1) & on, A[:, S:].any(axis=1) & on
    return np.array([(sat & ~ap).sum(), (ap & ~sat).sum(), (sat & ap).sum(), (~on).sum()]) / K


def budget(M, K):
    gens = int(round(BASE_GENS * K * (S + M) / BASE_BITS))
    probe = int(round(0.1 * gens))
    calls = N_LIB * POP * (probe + 1) + POP * (gens - probe)
    return gens, probe, calls


def path(M, K, filename):
    folder = os.path.join(ROOT, scenario_name(M, K), "scaled_generations")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, filename)


def pde(f, theta, seed, M, K, gens):
    dim = K * (S + M + 1)
    init = np.random.default_rng(seed).random((POP, dim))
    gene, _, conv = run_pde(f, dim, gens, POP, theta,
                            rng=np.random.default_rng(seed + 1),
                            init_pop=init, jitter=0.0)
    return np.maximum.accumulate(conv), gene


def guard_trace(race, leader, probe):
    """race (N_LIB, probe), leader (gens): interleaved race, then leader alone."""
    gens = leader.size
    i = np.arange(gens)
    calls = np.where(i < probe, N_LIB * POP * (i + 2),
                     N_LIB * POP * (probe + 1) + POP * (i - probe + 1))
    best = np.where(i < probe, race.max(axis=0)[np.minimum(i, probe - 1)], leader)
    return calls, np.maximum.accumulate(best)


def ga_trace(conv):
    return POP * (np.arange(conv.size) + 2), conv


def _wait_for_base(M, K):
    """The fresh reference must exist; wait for Scenario_Grid if still running."""
    while True:
        d = G0._load(M, K)
        if d is not None and d["done"].all():
            return d
        print(f"  waiting for Scenario_Grid M={M} K={K} ...", flush=True)
        time.sleep(120)


def run(M, K, name="sumrate"):
    t0 = time.time()
    base = _wait_for_base(M, K)
    gens, probe, calls = budget(M, K)
    ga_gens = calls // POP - 1
    nt = len(TARGET_SEEDS)
    lib = base["library"]
    ckpt = path(M, K, "data.npz")
    if os.path.exists(ckpt):
        d = dict(np.load(ckpt))
        print(f"=== resume scaled M={M} K={K}: {int(d['done'].sum())}/{nt} done ===")
        d.setdefault("mix", np.full((len(ARMS), nt, len(MIX)), np.nan))
    else:
        d = {"done": np.zeros(nt, bool), "gens": gens, "probe": probe, "calls": calls,
             "race": np.zeros((nt, N_LIB, probe)), "lead": np.zeros(nt, int),
             "conv_guard": np.zeros((nt, gens)),
             "conv_GA": np.zeros((nt, ga_gens)), "conv_HGA": np.zeros((nt, ga_gens)),
             "minrate": np.zeros((len(ARMS), nt)), "served": np.zeros((len(ARMS), nt)),
             "mix": np.full((len(ARMS), nt, len(MIX)), np.nan),
             "time_s": np.zeros((len(ARMS), nt))}
        print(f"=== Scaled M={M} K={K}: D={K * (S + M + 1)}, G={gens}, probe={probe}, "
              f"{calls:,} calls/arm (fresh {FRESH_CALLS:,}) ===", flush=True)
    old_probe = G0.PROBE

    for t, seed in enumerate(TARGET_SEEDS):
        if d["done"][t]:
            continue
        rm = build_channel(seed, M, K)
        f = make_objective(name, rm, PMAX)
        genes = {}

        ts = time.time()
        race = np.stack([pde(f, th, seed + 7000, M, K, probe)[0] for th in lib])
        assert np.allclose(race[:, :old_probe], base["race"][t][:, :old_probe]), \
            "race prefix differs from Scenario_Grid - seeds or operators changed"
        lead = int(np.argmax(race[:, -1]))
        conv, genes["guard"] = pde(f, lib[lead], seed + 7000, M, K, gens)
        assert np.allclose(conv[:probe], race[lead])
        d["race"][t], d["lead"][t], d["conv_guard"][t] = race, lead, conv
        d["time_s"][0, t] = time.time() - ts

        for a, alg in ((1, run_ga), (2, run_hga)):
            ts = time.time()
            genes[ARMS[a]], _, c = alg(f, S, M, K, ga_gens, POP,
                                       rng=np.random.default_rng(seed + 9000 + a - 1))
            d[f"conv_{ARMS[a]}"][t] = np.maximum.accumulate(c)
            d["time_s"][a, t] = time.time() - ts

        for a, arm in enumerate(ARMS):
            r = per_user_rates(genes[arm], rm, PMAX)
            d["minrate"][a, t], d["served"][a, t] = r.min(), (r > SERVED_MBPS).sum()
            d["mix"][a, t] = link_mix(genes[arm], r, M, K)
        d["done"][t] = True
        np.savez(ckpt, **d)
        fr = base["fresh"][t]
        print(f"  M={M} K={K} target {t + 1}/{nt}  fresh={fr:.5g}  guard={conv[-1]:.5g}  "
              f"GA={d['conv_GA'][t, -1]:.5g}  HGA={d['conv_HGA'][t, -1]:.5g} "
              f"[{time.time() - t0:.0f}s]", flush=True)
    return write_scenario(M, K)


def summarize(M, K):
    base, d = G0._load(M, K), dict(np.load(path(M, K, "data.npz")))
    nt, probe, calls = len(base["fresh"]), int(d["probe"]), int(d["calls"])
    fresh = base["fresh"]
    tr = {"Fresh MetaDE": [fresh_trace(base, t) for t in range(nt)],
          "Guard k=5": [guard_trace(d["race"][t], d["conv_guard"][t], probe) for t in range(nt)],
          "GA": [ga_trace(d["conv_GA"][t]) for t in range(nt)],
          "HGA": [ga_trace(d["conv_HGA"][t]) for t in range(nt)]}
    final = {k: np.array([v[-1] for _, v in tr[k]]) for k in tr}
    guard = final["Guard k=5"]
    stat_row = {"Fresh MetaDE": None, "Guard k=5": 0, "GA": 1, "HGA": 2}
    out = {"M": M, "K": K, "channels": nt, "generations": int(d["gens"]), "probe": probe,
           "calls_per_arm": calls, "fresh_calls": FRESH_CALLS,
           "library_one_time_calls": N_LIB * FRESH_CALLS, "arms": {}, "calls_to_target": {}}
    for arm, v in final.items():
        loss = 100 * (fresh - v) / np.abs(fresh)
        st = {"mean_value": float(v.mean()), "mean_loss_vs_fresh": float(loss.mean()),
              "feasible": int((v > 0).sum()),            # < channels only under a rate floor
              "mean_value_feasible": float(v[v > 0].mean()) if (v > 0).any() else None,
              "worst_loss_vs_fresh": float(loss.max()),
              "calls_per_run": FRESH_CALLS if arm == "Fresh MetaDE" else calls}
        if arm != "Guard k=5":
            diff = guard - v
            nz = np.abs(diff) > 1e-3
            st["guard_wins"], st["guard_losses"] = int((diff > 1e-3).sum()), int((diff < -1e-3).sum())
            st["wilcoxon_p"] = float(wilcoxon(guard[nz], v[nz]).pvalue) if nz.any() else 1.0
        r = stat_row[arm]
        src, rr = (base, 0) if r is None else (d, r)
        st["mean_served_users"] = float(src["served"][rr].mean())
        st["mean_min_user_rate"] = float(src["minrate"][rr].mean())
        st["mean_cpu_s"] = float(src["time_s"][rr].mean())
        if r is not None and "mix" in d and not np.isnan(d["mix"][r]).any():
            st["link_mix"] = dict(zip(MIX, d["mix"][r].mean(axis=0).tolist()))
        out["arms"][arm] = st
    for eps in EPS:
        row = {}
        for arm in tr:
            c = np.array([calls_to(*tr[arm][t], fresh[t] - eps * abs(fresh[t])) for t in range(nt)])
            row[arm] = {"median": float(np.median(c)), "solved": int(np.isfinite(c).sum()),
                        "calls": c.tolist()}
        out["calls_to_target"][f"{eps:g}"] = row
    with open(path(M, K, "summary.json"), "w", encoding="utf-8") as h:
        json.dump(out, h, indent=2)
    return out, tr


def _calls(x):
    return f"{x:,.0f}" if np.isfinite(x) else "not reached"


def write_table(M, K, sm):
    nt = sm["channels"]
    L = [f"# Scenario {scenario_name(M, K)} — generations scaled to gene length",
         "",
         f"1 satellite, {M} APs, {K} users. G = 300 × K(S+M)/110 = **{sm['generations']}** "
         f"generations, race probe = {sm['probe']} generations. Guard, GA and HGA each get "
         f"**{sm['calls_per_arm']:,} calls/channel**; fresh MetaDE keeps its "
         f"{sm['fresh_calls']:,}. Same {nt} channels and theta library as `../table.md`.",
         "",
         "## Algorithm comparison",
         "",
         "| Algorithm | Calls/channel | Mean sum-rate (Mbps) | Loss vs fresh, mean / worst (%) "
         "| Guard wins / losses | Wilcoxon p | Served users | Min user rate (Mbps) | CPU/channel (s) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for arm in ("Fresh MetaDE", "Guard k=5", "GA", "HGA"):
        st = sm["arms"][arm]
        wl = f"{st['guard_wins']} / {st['guard_losses']}" if "guard_wins" in st else "—"
        p = f"{st['wilcoxon_p']:.2g}" if "wilcoxon_p" in st else "—"
        b = "**" if arm == "Guard k=5" else ""
        L.append(f"| {b}{arm}{b} | {st['calls_per_run']:,} | {b}{st['mean_value']:.2f}{b} | "
                 f"{st['mean_loss_vs_fresh']:.3f} / {st['worst_loss_vs_fresh']:.3f} | {wl} | {p} "
                 f"| {st['mean_served_users']:.1f} / {K} | {st['mean_min_user_rate']:.3f} "
                 f"| {st['mean_cpu_s']:.1f} |")
    if any(sm["arms"][a]["feasible"] < nt for a in sm["arms"]):
        L += ["", "## Rate floor: channels where every user meets it", "",
              "Infeasible channels score minus the total shortfall (Mbps), so the means above mix "
              "Mbps with shortfall. Read this table first.", "",
              "| Algorithm | Feasible channels | Mean sum-rate on its feasible channels (Mbps) |",
              "|---|---|---|"]
        for arm in ("Fresh MetaDE", "Guard k=5", "GA", "HGA"):
            st = sm["arms"][arm]
            mv = f"{st['mean_value_feasible']:.2f}" if st["mean_value_feasible"] is not None else "—"
            L.append(f"| {arm} | {st['feasible']} / {nt} | {mv} |")
    if "link_mix" in sm["arms"]["Guard k=5"]:
        L += ["", "## How users are served (share of the K users, mean over channels)", "",
              "| Algorithm | " + " | ".join(MIX) + " |", "|---|" + "---|" * len(MIX)]
        for arm in ("Guard k=5", "GA", "HGA"):
            mx = sm["arms"][arm]["link_mix"]
            L.append(f"| {arm} | " + " | ".join(f"{100 * mx[m]:.1f} %" for m in MIX) + " |")
    L += ["",
          "## Calls needed to reach the same fitness",
          "",
          "Target = fresh final value of that channel − ε × |fresh| (= (1 − ε) × fresh when "
          "fresh > 0); first call at which the "
          "best-so-far reaches it. Median over channels (solved in brackets). The guard's calls "
          "include the whole race.",
          "",
          "| Target | Fresh MetaDE | Guard k=5 | GA | HGA | Fresh / guard |",
          "|---|---|---|---|---|---|"]
    for eps in EPS:
        c = sm["calls_to_target"][f"{eps:g}"]
        cell = {a: f"{_calls(c[a]['median'])} ({c[a]['solved']}/{nt})" for a in c}
        fg = (f"{c['Fresh MetaDE']['median'] / c['Guard k=5']['median']:.1f}×"
              if np.isfinite(c["Guard k=5"]["median"]) else "guard misses")
        L.append(f"| {100 * (1 - eps):g} % | {cell['Fresh MetaDE']} | **{cell['Guard k=5']}** "
                 f"| {cell['GA']} | {cell['HGA']} | {fg} |")
    L += ["",
          f"The library ({sm['library_one_time_calls']:,} calls) is paid once, not per channel.",
          "",
          "Figures: `fig_sumrate_algorithms.png`, `fig_budget_fresh_vs_guard.png`."]
    with open(path(M, K, "table.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")


def plot_algorithms(M, K, sm, tr):
    import matplotlib.pyplot as plt
    from ..demo.Demo_SlideFigures import GREY, LGREY, NAVY, RED, _frame

    order = ("GA", "HGA", "Guard k=5", "Fresh MetaDE")
    cols = {"GA": GREY, "HGA": LGREY, "Guard k=5": RED, "Fresh MetaDE": NAVY}
    per = {a: np.array([v[-1] for _, v in tr[a]]) for a in order}
    f, ax = plt.subplots(figsize=(7.5, 4.3))
    rng = np.random.default_rng(0)
    for i, a in enumerate(order):
        v = per[a]
        ax.bar(i, v.mean(), 0.6, color=cols[a], alpha=0.9)
        ax.scatter(i + rng.uniform(-0.18, 0.18, v.size), v, s=12, color="black",
                   alpha=0.45, zorder=3)
        ax.text(i, v.mean(), f"{v.mean():.1f}", ha="center", va="bottom", fontsize=12)
    ax.set_xticks(range(4), [f"{a}\n{sm['arms'][a]['calls_per_run']:,} calls" for a in order],
                  fontsize=12)
    lo, hi = min(v.min() for v in per.values()), max(v.max() for v in per.values())
    ax.set_ylim(lo - 0.08 * (hi - lo), hi + 0.08 * (hi - lo))
    ax.set_ylabel("sum-rate (Mbps)")
    ax.set_title(f"1 sat, {M} APs, {K} users — {sm['generations']} generations")
    _frame(ax)
    f.tight_layout(pad=1.5)
    out = path(M, K, "fig_sumrate_algorithms.png")
    f.savefig(out, dpi=220, facecolor="white")
    plt.close(f)
    print("wrote", out)


def plot_budget(M, K, sm, tr):
    import matplotlib.pyplot as plt
    from ..demo.Demo_SlideFigures import GREY, NAVY, RED, _frame

    fresh = np.array([v[-1] for _, v in tr["Fresh MetaDE"]])
    grid = np.unique(np.round(np.geomspace(20, FRESH_CALLS, 500)).astype(int))
    f, ax = plt.subplots(figsize=(7.5, 4.3))
    lows = []
    for arm, col in (("Fresh MetaDE", NAVY), ("Guard k=5", RED)):
        rel = np.full((len(fresh), grid.size), np.nan)
        for t, (c, v) in enumerate(tr[arm]):
            idx = np.searchsorted(c, grid, side="right") - 1
            ok = (idx >= 0) & (grid <= c[-1])
            rel[t, ok] = 100 * v[idx[ok]] / fresh[t]
        with np.errstate(all="ignore"):
            med = np.nanmedian(rel, axis=0)
        ax.plot(grid, med, color=col, lw=2.4, label=arm)
        lows.append(np.nanmin(med[grid >= 1000]))
    c = sm["calls_to_target"]["0.001"]
    cf, cg = c["Fresh MetaDE"]["median"], c["Guard k=5"]["median"]
    ax.axhline(99.9, color=GREY, ls="--", lw=0.9)
    for x, col in ((cf, NAVY), (cg, RED)):
        if np.isfinite(x):
            ax.axvline(x, color=col, ls=":", lw=1.4)
            ax.plot(x, 99.9, "o", color=col, ms=7, zorder=4)
    if np.isfinite(cg):
        note = (f"same 99.9 % fitness:\nguard {cg:,.0f} calls\nfresh {cf:,.0f} calls\n"
                f"→ {cf / cg:.1f}× fewer")
    else:
        note = (f"guard reaches 99.9 % of fresh on\n{c['Guard k=5']['solved']}/{sm['channels']} "
                f"channels within {sm['calls_per_arm']:,} calls")
    ax.annotate(note, xy=(0.03, 0.05), xycoords="axes fraction", fontsize=11)
    ax.set_xscale("log")
    ax.set_xlim(1000, FRESH_CALLS * 1.15)
    ax.set_ylim(max(min(lows) - 1, 50), 100.6)
    ax.set_xlabel("objective calls (log)")
    ax.set_ylabel("best so far, % of fresh final (median)")
    ax.set_title(f"1 sat, {M} APs, {K} users — guard {sm['generations']} generations")
    ax.legend(loc="lower right")
    _frame(ax)
    f.tight_layout(pad=1.5)
    out = path(M, K, "fig_budget_fresh_vs_guard.png")
    f.savefig(out, dpi=220, facecolor="white")
    plt.close(f)
    print("wrote", out)


def write_scenario(M, K):
    p = path(M, K, "data.npz")
    if not os.path.exists(p) or not np.load(p)["done"].all():
        return None
    sm, tr = summarize(M, K)
    write_table(M, K, sm)
    plot_algorithms(M, K, sm, tr)
    plot_budget(M, K, sm, tr)
    return sm


def write_overview():
    rows = []
    for M, K in SCENARIOS:
        p = path(M, K, "summary.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as h:
                rows.append(json.load(h))
    L = ["# Scenario overview — generations scaled to gene length", "",
         "G = 300 × K(S+M)/110; guard, GA, HGA get equal calls; fresh MetaDE stays at "
         f"{FRESH_CALLS:,}. Mean sum-rate (Mbps) over 20 channels, then median calls to "
         "reach 99.9 % of the fresh final value.", "",
         "| Scenario | G | Calls/arm | GA | HGA | Guard k=5 | Fresh | Guard vs GA p | Guard vs HGA p "
         "| To 99.9 %: fresh | guard | fresh / guard |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        a, c = r["arms"], r["calls_to_target"]["0.001"]
        cf, cg = c["Fresh MetaDE"]["median"], c["Guard k=5"]["median"]
        name = scenario_name(r["M"], r["K"])
        L.append(f"| [{name}]({name}/scaled_generations/table.md) | {r['generations']} "
                 f"| {r['calls_per_arm']:,} | {a['GA']['mean_value']:.2f} | {a['HGA']['mean_value']:.2f} "
                 f"| **{a['Guard k=5']['mean_value']:.2f}** | {a['Fresh MetaDE']['mean_value']:.2f} "
                 f"| {a['GA']['wilcoxon_p']:.2g} | {a['HGA']['wilcoxon_p']:.2g} "
                 f"| {_calls(cf)} | {_calls(cg)} ({c['Guard k=5']['solved']}/20) "
                 f"| {f'{cf / cg:.1f}×' if np.isfinite(cg) else '—'} |")
    out = os.path.join(ROOT, "OVERVIEW_scaled_generations.md")
    with open(out, "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("wrote", out)


def plot():
    for M, K in SCENARIOS:
        write_scenario(M, K)
    write_overview()


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "plot":
        plot()
    else:
        run(int(sys.argv[1]), int(sys.argv[2]))
        write_overview()
