"""Scenario_Diagnose - why does MetaDE lose at large K?  Three experiments on
the same 20 target channels of Scenario_Grid / Scenario_GridScaled
(1 satellite, M = 10, K in {50, 100, 200}).

Exp 1 - depth.  Fresh paper MetaDE restarts every executor from one random
    population and runs it 60 generations (300 in the power-up), so its answer
    comes from a trajectory of at most 300 generations whatever K is.  Keep
    its 365,040-call budget, trade breadth for depth:
        D0  meta_iters 20, base_iters  60   (Scenario_Grid, reused)
        D1  meta_iters  5, base_iters 151   (363,840 calls, power-up 755 gen)
        D2  meta_iters  1, base_iters 253   (364,800 calls, power-up 1,265 gen)
Exp 2 - initialisation and representation, at the guard's budget
    (Scenario_GridScaled: G = 300 K(S+M)/110, probe 0.1 G):
        GA / HGA without the seeded all-ones individual
        guard with the all-ones individual in its initial population
        guard with the binary operator of Alg_BinaryPDE on the bits
Exp 3 - theta horizon.  The library theta were scored after 60 generations
    and are deployed for G.
        3a  every library theta run the full G (oracle best-of-5, does the
            probe leader stay the best?)
        3b  libraries learned again on the same 5 source channels:
              short4  base_iters 60, meta_iters 4     (control)
              long    base_iters G,  meta_iters 4     (deployment horizon)
            each deployed as guard k=5 exactly like Scenario_GridScaled.

One job per process; every target is checkpointed:
    python3 -m metade.scenario.Scenario_Diagnose exp1 10 200 D1
    python3 -m metade.scenario.Scenario_Diagnose exp2 10 200 ga|guard
    python3 -m metade.scenario.Scenario_Diagnose exp3a 10 200
    python3 -m metade.scenario.Scenario_Diagnose exp3lib 10 200 long 0..4|short4 all
    python3 -m metade.scenario.Scenario_Diagnose exp3guard 10 200
    python3 -m metade.scenario.Scenario_Diagnose report
Writes results/11_diagnose_metade/S1_M10_K<K>/ (tables and figures separate).
"""

import json
import os
import sys
import time

import numpy as np
from scipy.stats import spearmanr, wilcoxon

from ..alg import run_ga, run_hga
from ..alg.Alg_BinaryPDE import run_binary_pde
from ..alg.Alg_MetaDE_Paper import paper_budget, run_metade_paper
from ..alg.Alg_PDE import run_pde
from ..demo.common import PMAX, RESULTS, S
from ..functions import make_objective, per_user_rates
from . import Scenario_Grid as G0
from . import Scenario_GridScaled as GS
from .Scenario_Grid import (FRESH_CALLS, N_LIB, POP, SERVED_MBPS, SOURCE_SEEDS,
                            TARGET_SEEDS, Tracer, build_channel, fresh_trace)

ROOT = os.path.join(RESULTS, "11_diagnose_metade")
SCENARIOS = [(10, 50), (10, 100), (10, 200)]
DEPTH = {"D1": dict(meta_iters=5, base_iters=151), "D2": dict(meta_iters=1, base_iters=253)}
LIBS = {"short4": lambda G: dict(meta_iters=4, base_iters=60),
        "long": lambda G: dict(meta_iters=4, base_iters=G)}
NT = len(TARGET_SEEDS)


def out(M, K, filename):
    folder = os.path.join(ROOT, f"S{S}_M{M}_K{K}")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, filename)


def _ckpt(p, init):
    if os.path.exists(p):
        return dict(np.load(p))
    return init()


def _save(p, d):
    np.savez(p, **d)


def pde(f, theta, seed, M, K, gens, binary=False, seed_full=False):
    """The Scenario_GridScaled executor, optionally binary or with the all-ones seed."""
    dim = K * (S + M + 1)
    init = np.random.default_rng(seed).random((POP, dim))
    if seed_full:
        init[0] = 1.0
    rng = np.random.default_rng(seed + 1)
    if binary:
        gene, _, conv = run_binary_pde(f, dim, K * (S + M), gens, POP, theta, rng=rng,
                                       init_pop=init)
    else:
        gene, _, conv = run_pde(f, dim, gens, POP, theta, rng=rng, init_pop=init, jitter=0.0)
    return np.maximum.accumulate(conv), gene


def guard(f, lib, seed, M, K, gens, probe, **kw):
    """Race every theta for probe generations, then the leader for gens."""
    race = np.stack([pde(f, th, seed + 7000, M, K, probe, **kw)[0] for th in lib])
    lead = int(np.argmax(race[:, -1]))
    conv, gene = pde(f, lib[lead], seed + 7000, M, K, gens, **kw)
    assert np.allclose(conv[:probe], race[lead])
    return race, lead, conv, gene


def served(gene, rm):
    return int((per_user_rates(gene, rm, PMAX) > SERVED_MBPS).sum())


def targets(M, K, d, p, tag, body):
    t0 = time.time()
    for t, seed in enumerate(TARGET_SEEDS):
        if d["done"][t]:
            continue
        rm = build_channel(seed, M, K)
        msg = body(t, seed, rm, make_objective("sumrate", rm, PMAX))
        d["done"][t] = True
        _save(p, d)
        print(f"  {tag} M={M} K={K} target {t + 1}/{NT}  {msg} [{time.time() - t0:.0f}s]",
              flush=True)


# ---------------------------------------------------------------- experiments
def exp1(M, K, variant):
    cfg = dict(DEPTH[variant], meta_pop=12, base_pop=20)
    calls = paper_budget(**cfg)
    p = out(M, K, f"exp1_depth_{variant}.npz")
    d = _ckpt(p, lambda: {"done": np.zeros(NT, bool), "fit": np.zeros(NT),
                          "theta": np.zeros((NT, 6)), "served": np.zeros(NT),
                          "ev_calls": np.zeros(0, int), "ev_vals": np.zeros(0),
                          "ev_target": np.zeros(0, int), "calls": calls})
    print(f"=== exp1 {variant} M={M} K={K}: {cfg}, {calls:,} calls ===", flush=True)

    def body(t, seed, rm, f):
        tr = Tracer(f)
        gene, d["fit"][t], d["theta"][t] = run_metade_paper(
            tr, S, M, K, rng=np.random.default_rng(seed + 50), **cfg)
        assert tr.n == calls
        d["served"][t] = served(gene, rm)
        keep = d["ev_target"] != t
        d["ev_calls"] = np.r_[d["ev_calls"][keep], tr.calls]
        d["ev_vals"] = np.r_[d["ev_vals"][keep], tr.vals]
        d["ev_target"] = np.r_[d["ev_target"][keep], np.full(len(tr.calls), t)]
        return f"fit={d['fit'][t]:.5g}"
    targets(M, K, d, p, f"exp1 {variant}", body)


def exp2(M, K, part):
    gens, probe, calls = GS.budget(M, K)
    lib = G0._load(M, K)["library"]
    p = out(M, K, f"exp2_{part}.npz")
    if part == "ga":
        ga_gens = calls // POP - 1
        d = _ckpt(p, lambda: {"done": np.zeros(NT, bool),
                              "conv_GA_noseed": np.zeros((NT, ga_gens)),
                              "conv_HGA_noseed": np.zeros((NT, ga_gens)),
                              "served": np.zeros((2, NT))})

        def body(t, seed, rm, f):
            for a, (name, alg) in enumerate((("GA", run_ga), ("HGA", run_hga))):
                # same rng as Scenario_GridScaled: only row 0 of the population differs
                gene, _, c = alg(f, S, M, K, ga_gens, POP, seed_full=False,
                                 rng=np.random.default_rng(seed + 9000 + a))
                d[f"conv_{name}_noseed"][t] = np.maximum.accumulate(c)
                d["served"][a, t] = served(gene, rm)
            return f"GA={d['conv_GA_noseed'][t, -1]:.5g} HGA={d['conv_HGA_noseed'][t, -1]:.5g}"
    else:
        d = _ckpt(p, lambda: {"done": np.zeros(NT, bool),
                              "conv_seeded": np.zeros((NT, gens)), "lead_seeded": np.zeros(NT, int),
                              "race_seeded": np.zeros((NT, N_LIB, probe)),
                              "conv_binary": np.zeros((NT, gens)), "lead_binary": np.zeros(NT, int),
                              "race_binary": np.zeros((NT, N_LIB, probe)),
                              "served": np.zeros((2, NT))})

        def body(t, seed, rm, f):
            for a, (name, kw) in enumerate((("seeded", {"seed_full": True}),
                                            ("binary", {"binary": True}))):
                race, lead, conv, gene = guard(f, lib, seed, M, K, gens, probe, **kw)
                d[f"race_{name}"][t], d[f"lead_{name}"][t], d[f"conv_{name}"][t] = race, lead, conv
                d["served"][a, t] = served(gene, rm)
            return f"seeded={d['conv_seeded'][t, -1]:.5g} binary={d['conv_binary'][t, -1]:.5g}"
    print(f"=== exp2 {part} M={M} K={K}: G={gens}, probe={probe}, {calls:,} calls ===", flush=True)
    targets(M, K, d, p, f"exp2 {part}", body)


def exp3a(M, K):
    gens, probe, _ = GS.budget(M, K)
    lib = G0._load(M, K)["library"]
    b = dict(np.load(GS.path(M, K, "data.npz")))
    p = out(M, K, "exp3a_oracle.npz")
    d = _ckpt(p, lambda: {"done": np.zeros(NT, bool), "full": np.zeros((NT, N_LIB, gens))})
    print(f"=== exp3a M={M} K={K}: every library theta for G={gens} ===", flush=True)

    def body(t, seed, rm, f):
        for i, th in enumerate(lib):
            if i == b["lead"][t]:
                d["full"][t, i] = b["conv_guard"][t]          # already run in GridScaled
            else:
                d["full"][t, i] = pde(f, th, seed + 7000, M, K, gens)[0]
        assert np.allclose(d["full"][t, :, :probe], b["race"][t])
        return "finals=" + " ".join(f"{v:.5g}" for v in d["full"][t, :, -1])
    targets(M, K, d, p, "exp3a", body)


def exp3lib(M, K, kind, which):
    gens, _, _ = GS.budget(M, K)
    cfg = dict(LIBS[kind](gens), meta_pop=12, base_pop=20, power_up=1)
    idx = range(N_LIB) if which == "all" else [int(which)]
    print(f"=== exp3lib {kind} M={M} K={K}: {cfg}, {paper_budget(**cfg):,} calls/source ===",
          flush=True)
    for s in idx:
        p = out(M, K, f"exp3_lib_{kind}_{s}.npy")
        if os.path.exists(p):
            continue
        t0 = time.time()
        seed = SOURCE_SEEDS[s]
        rm = build_channel(seed, M, K)
        _, fit, theta = run_metade_paper(make_objective("sumrate", rm, PMAX), S, M, K,
                                         rng=np.random.default_rng(seed + 50), verbose=True, **cfg)
        np.save(p, theta)
        print(f"  exp3lib {kind} M={M} K={K} library {s + 1}/{N_LIB}: {np.round(theta, 2)} "
              f"fit={fit:.5g} [{time.time() - t0:.0f}s]", flush=True)


def _library(M, K, kind):
    paths = [out(M, K, f"exp3_lib_{kind}_{s}.npy") for s in range(N_LIB)]
    while not all(os.path.exists(q) for q in paths):
        print(f"  waiting for library {kind} M={M} K={K} ...", flush=True)
        time.sleep(120)
    return np.stack([np.load(q) for q in paths])


def exp3guard(M, K):
    gens, probe, calls = GS.budget(M, K)
    libs = {k: _library(M, K, k) for k in LIBS}
    p = out(M, K, "exp3_guard.npz")
    d = _ckpt(p, lambda: {"done": np.zeros(NT, bool), "served": np.zeros((2, NT)),
                          **{f"conv_{k}": np.zeros((NT, gens)) for k in LIBS},
                          **{f"lead_{k}": np.zeros(NT, int) for k in LIBS},
                          **{f"race_{k}": np.zeros((NT, N_LIB, probe)) for k in LIBS}})
    for k, lib in libs.items():
        d[f"lib_{k}"] = lib
    print(f"=== exp3guard M={M} K={K}: G={gens}, probe={probe}, {calls:,} calls ===", flush=True)

    def body(t, seed, rm, f):
        for a, k in enumerate(LIBS):
            race, lead, conv, gene = guard(f, libs[k], seed, M, K, gens, probe)
            d[f"race_{k}"][t], d[f"conv_{k}"][t], d[f"lead_{k}"][t] = race, conv, lead
            d["served"][a, t] = served(gene, rm)
        return " ".join(f"{k}={d[f'conv_{k}'][t, -1]:.5g}" for k in LIBS)
    targets(M, K, d, p, "exp3guard", body)


# --------------------------------------------------------------------- report
def _load(M, K, name):
    p = out(M, K, name)
    return dict(np.load(p)) if os.path.exists(p) else None


def _cmp(ref, v):
    """Mean of v, % vs ref, wins/losses of v over ref, paired Wilcoxon p."""
    diff = v - ref
    nz = np.abs(diff) > 1e-3
    pv = float(wilcoxon(v[nz], ref[nz]).pvalue) if nz.sum() > 0 else 1.0
    return {"mean": float(v.mean()), "pct": float(100 * np.mean(diff / np.abs(ref))),
            "wins": int((diff > 1e-3).sum()), "losses": int((diff < -1e-3).sum()), "p": pv}


def _fmt(n):
    return f"{n:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _row(name, calls, c, served_):
    return (f"| {name} | {calls:,} | {_fmt(c['mean'])} | {c['pct']:+.2f} % | "
            f"{c['wins']}/{c['losses']} | {c['p']:.3g} | {served_:.1f} |")


def _curve(calls, vals, grid):
    """Best-so-far step function sampled on grid (nan before the first value)."""
    i = np.searchsorted(calls, grid, side="right") - 1
    return np.where(i >= 0, vals[np.clip(i, 0, None)], np.nan)


def _plot(fname, title, curves, grid, ref, xlabel="objective calls"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    tail = []
    for label, (tr, style) in curves.items():
        y = np.nanmean(np.stack([_curve(c, v, grid) / r for (c, v), r in zip(tr, ref)]), axis=0)
        ax.plot(grid, y, style, label=label, lw=1.6)
        tail.append(np.nanmin(y[grid >= grid[-1] / 100]))
    ax.set_xscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("best sum-rate / guard final (mean of 20 channels)")
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    ax.set_ylim(max(min(tail) - 0.02, 0), None)
    fig.tight_layout()
    fig.savefig(fname, dpi=140)
    plt.close(fig)


def report_scenario(M, K):
    gens, probe, calls = GS.budget(M, K)
    base = G0._load(M, K)
    b = dict(np.load(GS.path(M, K, "data.npz")))
    g_tr = [GS.guard_trace(b["race"][t], b["conv_guard"][t], probe) for t in range(NT)]
    guard_fin = np.array([v[-1] for _, v in g_tr])
    fresh = base["fresh"]
    sv = {"guard": b["served"][0].mean(), "GA": b["served"][1].mean(),
          "HGA": b["served"][2].mean(), "fresh": base["served"][0].mean()}
    summ = {"M": M, "K": K, "G": gens, "probe": probe, "guard_calls": calls}
    grid = np.unique(np.geomspace(100, FRESH_CALLS, 400).astype(int))
    head = ("| Arm | Calls | Sum-rate (Mbps) | so với {ref} | thắng/thua | p (Wilcoxon) | user phục vụ |\n"
            "|---|---|---|---|---|---|---|")
    lines = [f"# Chẩn đoán MetaDE — 1 vệ tinh, {M} AP, {K} user\n",
             f"20 kênh đích như Scenario_Grid. Guard dùng G = {gens}, probe = {probe}, "
             f"{calls:,} calls (Scenario_GridScaled). Fresh = 365.040 calls.\n"]

    e1 = {v: _load(M, K, f"exp1_depth_{v}.npz") for v in DEPTH}
    if all(x is not None and x["done"].all() for x in e1.values()):
        lines += ["## Thí nghiệm 1 — độ sâu của fresh MetaDE (cùng ~365k calls)\n",
                  head.format(ref="Guard"),
                  _row("Guard k=5 (tham chiếu)", calls, _cmp(guard_fin, guard_fin), sv["guard"]),
                  _row("D0 fresh: 20 vòng meta × 60 thế hệ", FRESH_CALLS, _cmp(guard_fin, fresh),
                       sv["fresh"])]
        s1 = {"D0": _cmp(guard_fin, fresh)}
        curves = {"Guard k=5": (g_tr, "k-"),
                  "D0: 20 × 60 gen (fresh)": ([fresh_trace(base, t) for t in range(NT)], "C3-")}
        for v, x in e1.items():
            cfg = DEPTH[v]
            c = _cmp(guard_fin, x["fit"])
            s1[v] = c
            lines.append(_row(f"{v}: {cfg['meta_iters']} vòng meta × {cfg['base_iters']} thế hệ "
                              f"(power-up {5 * cfg['base_iters']})", int(x["calls"]), c,
                              x["served"].mean()))
            m = x["ev_target"]
            curves[f"{v}: {cfg['meta_iters']} × {cfg['base_iters']} gen"] = (
                [(x["ev_calls"][m == t].astype(float), x["ev_vals"][m == t]) for t in range(NT)],
                {"D1": "C1-", "D2": "C2-"}[v])
        d2_vs_d0 = _cmp(fresh, e1["D2"]["fit"])
        s1["D2_vs_D0"] = d2_vs_d0
        lines += ["", f"D2 so với D0: {d2_vs_d0['pct']:+.2f} %, thắng/thua {d2_vs_d0['wins']}/"
                      f"{d2_vs_d0['losses']}, p = {d2_vs_d0['p']:.3g}.\n",
                  "Hình: `fig_exp1_depth.png`.\n"]
        summ["exp1"] = s1
        _plot(out(M, K, "fig_exp1_depth.png"),
              f"Exp 1 — depth vs breadth at 365k calls (M={M}, K={K})", curves, grid, guard_fin)

    e2g, e2d = _load(M, K, "exp2_ga.npz"), _load(M, K, "exp2_guard.npz")
    if e2g is not None and e2d is not None and e2g["done"].all() and e2d["done"].all():
        ga, hga = b["conv_GA"][:, -1], b["conv_HGA"][:, -1]
        arms = [("GA (gieo all-ones)", ga, sv["GA"]),
                ("GA không gieo", e2g["conv_GA_noseed"][:, -1], e2g["served"][0].mean()),
                ("HGA (gieo all-ones)", hga, sv["HGA"]),
                ("HGA không gieo", e2g["conv_HGA_noseed"][:, -1], e2g["served"][1].mean()),
                ("Guard (DE thực, khởi tạo ngẫu nhiên)", guard_fin, sv["guard"]),
                ("Guard + gieo all-ones", e2d["conv_seeded"][:, -1], e2d["served"][0].mean()),
                ("Guard + toán tử nhị phân", e2d["conv_binary"][:, -1], e2d["served"][1].mean())]
        lines += ["## Thí nghiệm 2 — khởi tạo và cách mã hoá (cùng số calls với Guard)\n",
                  head.format(ref="Guard")]
        s2 = {}
        for name, v, s_ in arms:
            c = _cmp(guard_fin, v)
            s2[name] = c
            lines.append(_row(name, calls, c, s_))
        best_ga = np.maximum(ga, hga)
        for name, key in (("Guard + toán tử nhị phân", "conv_binary"), ("Guard + gieo all-ones", "conv_seeded")):
            c = _cmp(best_ga, e2d[key][:, -1])
            s2[f"{name} vs max(GA,HGA)"] = c
        lines += ["", "So với max(GA, HGA) từng kênh: " + "; ".join(
            f"{n}: {s2[n + ' vs max(GA,HGA)']['pct']:+.2f} % (p = {s2[n + ' vs max(GA,HGA)']['p']:.3g})"
            for n in ("Guard + toán tử nhị phân", "Guard + gieo all-ones")) + ".\n",
                  "Hình: `fig_exp2_init_representation.png`.\n"]
        summ["exp2"] = s2
        ga_tr = lambda conv: [GS.ga_trace(c) for c in conv]
        curves = {"Guard (real DE)": (g_tr, "k-"),
                  "Guard + all-ones seed": ([GS.guard_trace(e2d["race_seeded"][t], e2d["conv_seeded"][t], probe)
                                             for t in range(NT)], "k--"),
                  "Guard + binary operator": ([GS.guard_trace(e2d["race_binary"][t], e2d["conv_binary"][t], probe)
                                               for t in range(NT)], "C2-"),
                  "GA": (ga_tr(b["conv_GA"]), "C0-"), "GA no seed": (ga_tr(e2g["conv_GA_noseed"]), "C0--"),
                  "HGA": (ga_tr(b["conv_HGA"]), "C1-"), "HGA no seed": (ga_tr(e2g["conv_HGA_noseed"]), "C1--")}
        _plot(out(M, K, "fig_exp2_init_representation.png"),
              f"Exp 2 — initialisation and representation (M={M}, K={K})", curves,
              np.unique(np.geomspace(100, calls, 400).astype(int)), guard_fin)

    e3a, e3g = _load(M, K, "exp3a_oracle.npz"), _load(M, K, "exp3_guard.npz")
    if e3a is not None and e3g is not None and e3a["done"].all() and e3g["done"].all():
        full = e3a["full"]                                      # (NT, 5, G)
        fin, at_probe = full[:, :, -1], full[:, :, probe - 1]
        at60 = full[:, :, min(59, gens - 1)]
        oracle = fin.max(axis=1)
        same_lead = int((fin.argmax(1) == b["lead"]).sum())
        same_60 = int((fin.argmax(1) == at60.argmax(1)).sum())
        rho = float(np.mean([spearmanr(at_probe[t], fin[t])[0] for t in range(NT)]))
        rho60 = float(np.mean([spearmanr(at60[t], fin[t])[0] for t in range(NT)]))
        lines += ["## Thí nghiệm 3 — tầm nhìn (horizon) của θ\n",
                  "### 3a. Chạy đủ G thế hệ cho cả 5 θ của thư viện gốc\n",
                  f"- θ dẫn đầu ở probe ({probe} thế hệ) cũng là θ tốt nhất ở G: **{same_lead}/20** kênh; "
                  f"θ tốt nhất ở thế hệ 60 cũng tốt nhất ở G: {same_60}/20.",
                  f"- Spearman trung bình giữa thứ hạng ở probe và ở G: {rho:.2f}; giữa thế hệ 60 và G: {rho60:.2f}.",
                  f"- Oracle best-of-5 ở G (không triển khai được, tốn 5× calls): "
                  f"{_fmt(oracle.mean())} Mbps, hơn Guard {100 * np.mean((oracle - guard_fin) / guard_fin):+.2f} %.",
                  "- Sum-rate cuối của từng θ (trung bình 20 kênh): " + ", ".join(
                      f"θ{i + 1} = {_fmt(fin[:, i].mean())}" for i in range(N_LIB)) + ".\n",
                  "### 3b. Học lại thư viện với executor dài\n",
                  head.format(ref="Guard gốc"),
                  _row("Guard, thư viện gốc (20 vòng × 60 thế hệ)", calls, _cmp(guard_fin, guard_fin), sv["guard"])]
        s3 = {"same_leader_probe": same_lead, "same_leader_60": same_60, "spearman_probe": rho,
              "spearman_60": rho60, "oracle": _cmp(guard_fin, oracle)}
        names = {"short4": "Guard, thư viện short4 (4 vòng × 60 thế hệ)",
                 "long": f"Guard, thư viện long (4 vòng × {gens} thế hệ)"}
        for a, k in enumerate(LIBS):
            c = _cmp(guard_fin, e3g[f"conv_{k}"][:, -1])
            s3[k] = c
            lines.append(_row(names[k], calls, c, e3g["served"][a].mean()))
        c = _cmp(e3g["conv_short4"][:, -1], e3g["conv_long"][:, -1])
        s3["long_vs_short4"] = c
        lines += ["", f"long so với short4 (tách riêng ảnh hưởng của horizon): {c['pct']:+.2f} %, "
                      f"thắng/thua {c['wins']}/{c['losses']}, p = {c['p']:.3g}.\n",
                  "θ = [F, CR, bl, br, dn, cs] (bl/br: 1 rand, 2 best, 3 pbest, 4 current; "
                  "cs: 1 bin, 2 exp, 3 arith):\n",
                  "| Thư viện | θ1 | θ2 | θ3 | θ4 | θ5 |", "|---|---|---|---|---|---|"]
        for k, lib in (("gốc", base["library"]), ("short4", e3g["lib_short4"]), ("long", e3g["lib_long"])):
            lines.append(f"| {k} | " + " | ".join(
                f"{th[0]:.2f}, {th[1]:.2f}, {int(th[2])}, {int(th[3])}, {int(th[4])}, {int(th[5])}"
                for th in lib) + " |")
        lines += ["", "Hình: `fig_exp3_horizon.png`.\n"]
        summ["exp3"] = s3
        lib_tr = lambda k: [GS.guard_trace(e3g[f"race_{k}"][t], e3g[f"conv_{k}"][t], probe)
                            for t in range(NT)]
        curves = {"Guard, original library": (g_tr, "k-"),
                  "Guard, short4 library": (lib_tr("short4"), "C1-"),
                  "Guard, long library": (lib_tr("long"), "C2-")}
        for i in range(N_LIB):
            curves[f"orig θ{i + 1} alone, full G"] = ([GS.ga_trace(full[t, i]) for t in range(NT)], ":")
        _plot(out(M, K, "fig_exp3_horizon.png"), f"Exp 3 — theta horizon (M={M}, K={K})", curves,
              np.unique(np.geomspace(100, calls, 400).astype(int)), guard_fin,
              xlabel="objective calls (dotted single-theta curves: one run, no race)")

    with open(out(M, K, "table.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(lines) + "\n")
    with open(out(M, K, "summary.json"), "w", encoding="utf-8") as h:
        json.dump(summ, h, indent=2)
    print(f"  wrote {out(M, K, 'table.md')}")


def report():
    for M, K in SCENARIOS:
        if G0._load(M, K) is not None and os.path.exists(GS.path(M, K, "data.npz")):
            report_scenario(M, K)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "report":
        report()
    else:
        M, K = int(a[1]), int(a[2])
        {"exp1": lambda: exp1(M, K, a[3]), "exp2": lambda: exp2(M, K, a[3]),
         "exp3a": lambda: exp3a(M, K), "exp3lib": lambda: exp3lib(M, K, a[3], a[4]),
         "exp3guard": lambda: exp3guard(M, K)}[a[0]]()
