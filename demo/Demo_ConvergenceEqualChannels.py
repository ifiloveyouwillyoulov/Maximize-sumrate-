"""Demo_ConvergenceEqualChannels - convergence curves on the SAME channels and
the SAME MetaDE variant as Demo_FullPipeline.

Why this exists
---------------
`convergence_<obj>.npz` (Demo_Convergence_Rate / _EE) and
`full_pipeline_<obj>.json` are two different experiments:

    convergence_*     thesis MetaDE (Alg_MetaDE), channels seed 100..119
    full_pipeline_*   paper  MetaDE (Alg_MetaDE_Paper), channels seed 3100..3119

Putting one in the left panel of a slide and the other in the right panel is
not defensible: the two panels do not describe the same run. This demo produces
a left panel drawn from the pipeline experiment itself, so both panels on the
slide come from one set of channels and one MetaDE.

What it runs, per target channel (20 of them, seeds 3100..3119):

    GA       300 generations, population 20   ->  6,020 calls
    HGA      300 generations, population 20   ->  6,020 calls
    guarded  5 library theta raced for 30 gen,
             leader continued to 300          ->  8,500 calls
    fresh    paper MetaDE from scratch        ->  365,040 calls  (final value
                                                  only - it has no comparable
                                                  per-generation axis)

The theta library is rebuilt from source channels 3000..3004 exactly as
Demo_FullPipeline builds it, with the same seeds, so the guarded curve here is
the same arm that the bar chart summarises.

Cost: roughly the same as one `Demo_FullPipeline` objective. Budget ~20 min per
objective on a laptop; run one objective per process.

    python3 -m metade.demo.Demo_ConvergenceEqualChannels sumrate
    python3 -m metade.demo.Demo_ConvergenceEqualChannels ee
    python3 -m metade.demo.Demo_ConvergenceEqualChannels trace sumrate

Writes results/equal_channels_<objective>.npz, which Demo_SlideFigures picks up
automatically in place of convergence_<objective>.npz.

`trace` reruns the library, the fresh Evolver and the guard race on the same
channels and seeds with every objective call counted, so all four methods can
share one axis (objective calls). Its final values must equal the npz above.
Writes results/equal_channels_<objective>_trace.npz.

`best_executor` reruns the fresh Evolver and keeps the per-generation curve of
the executor that produced its final answer (usually a power-up executor,
5 x 60 = 300 generations), so fresh can be drawn on the generation axis.
Writes results/equal_channels_<objective>_fresh_executor.npz.
"""

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ..alg import run_ga, run_hga
from ..alg.Alg_MetaDE_Paper import run_metade_paper
from .common import K, M, PMAX, result_path, S, build_channel
from .Demo_FullPipeline import (GENS, N_SOURCES, N_TARGETS, PAPER_CFG, POP,
                                PROBE, SEED_BASE, executor, objective)


def run(name="sumrate"):
    t0 = time.time()
    print(f"=== Equal-channel convergence: {name} ===", flush=True)

    # --- theta library, identical to Demo_FullPipeline -----------------------
    library = []
    for s in range(N_SOURCES):
        rm = build_channel(SEED_BASE + s)
        _, _, theta = run_metade_paper(objective(name, rm), S, M, K,
                                       rng=np.random.default_rng(SEED_BASE + 50 + s),
                                       **PAPER_CFG)
        library.append(theta)
        print(f"  library theta {s + 1}/{N_SOURCES} [{time.time() - t0:.0f}s]",
              flush=True)

    conv_ga = np.zeros((N_TARGETS, GENS))
    conv_hga = np.zeros((N_TARGETS, GENS))
    conv_guard = np.zeros((N_TARGETS, GENS))
    fresh = np.zeros(N_TARGETS)

    for t in range(N_TARGETS):
        seed = SEED_BASE + 100 + t
        rm = build_channel(seed)
        f = objective(name, rm)

        # reference: full Evolver, final value only
        _, fresh[t], _ = run_metade_paper(
            f, S, M, K, rng=np.random.default_rng(seed + 50), **PAPER_CFG)

        # guarded transfer: race the library for PROBE generations, keep leader
        curves = np.stack([executor(f, th, seed + 7000)[0] for th in library])
        conv_guard[t] = curves[int(np.argmax(curves[:, PROBE - 1]))]

        for alg, store in ((run_ga, conv_ga), (run_hga, conv_hga)):
            _, _, c = alg(f, S, M, K, GENS, POP,
                          rng=np.random.default_rng(seed + 9000 +
                                                    (0 if alg is run_ga else 1)))
            store[t] = np.maximum.accumulate(c)[:GENS]

        print(f"  target {t + 1}/{N_TARGETS}  fresh={fresh[t]:.4g}  "
              f"guard={conv_guard[t, -1]:.4g}  GA={conv_ga[t, -1]:.4g}  "
              f"HGA={conv_hga[t, -1]:.4g} [{time.time() - t0:.0f}s]", flush=True)

    out = result_path(f"equal_channels_{name}.npz")
    np.savez(out, conv_GA=conv_ga, conv_HGA=conv_hga,
             conv_guard=conv_guard, fresh=fresh, library=np.array(library))
    print(f"  wrote {out}  [{time.time() - t0:.0f}s]")
    return out


def _fresh_best_executor(args):
    from ..alg import Alg_MetaDE_Paper as AP
    name, t = args
    seed = SEED_BASE + 100 + t
    runs, orig = [], AP.run_pde

    def logged(*a, **kw):
        gene, fit, conv = orig(*a, **kw)
        runs.append((fit, np.maximum.accumulate(conv)))
        return gene, fit, conv
    AP.run_pde = logged
    try:
        _, fit, _ = AP.run_metade_paper(objective(name, build_channel(seed)), S, M, K,
                                        rng=np.random.default_rng(seed + 50), **PAPER_CFG)
    finally:
        AP.run_pde = orig
    fits = np.array([r[0] for r in runs])
    j = int(np.nonzero(fits == fits.max())[0][0])       # first executor reaching the answer
    conv = runs[j][1]
    full = np.full(GENS, conv[-1])
    full[:min(GENS, conv.size)] = conv[:GENS]
    return fit, full, conv.size, j, len(runs)


def run_best_executor(name="sumrate", workers=8):
    base = np.load(result_path(f"equal_channels_{name}.npz"))
    with ProcessPoolExecutor(workers) as ex:
        res = list(ex.map(_fresh_best_executor, [(name, t) for t in range(N_TARGETS)]))
    fit = np.array([r[0] for r in res])
    assert np.allclose(fit, base["fresh"]), "fresh differs from the saved run"
    out = result_path(f"equal_channels_{name}_fresh_executor.npz")
    np.savez(out, fresh=fit, conv=np.stack([r[1] for r in res]),
             length=np.array([r[2] for r in res]), index=np.array([r[3] for r in res]),
             n_executors=np.array([r[4] for r in res]))
    print(f"  executor lengths {sorted(set(r[2] for r in res))}, "
          f"index {[r[3] for r in res]} of {res[0][4]}")
    print(f"  wrote {out}")
    return out


class _Tracer:
    """Counts objective calls; logs (call index, best so far) at each improvement."""

    def __init__(self, f):
        self.f, self.n, self.best, self.calls, self.vals = f, 0, -np.inf, [], []

    def __call__(self, x):
        v = self.f(x)
        self.n += 1
        if v > self.best:
            self.best = v
            self.calls.append(self.n)
            self.vals.append(v)
        return v


def _library_theta(args):
    name, s = args
    rm = build_channel(SEED_BASE + s)
    return run_metade_paper(objective(name, rm), S, M, K,
                            rng=np.random.default_rng(SEED_BASE + 50 + s), **PAPER_CFG)[2]


def _fresh_trace(args):
    name, t = args
    seed = SEED_BASE + 100 + t
    tr = _Tracer(objective(name, build_channel(seed)))
    _, fit, _ = run_metade_paper(tr, S, M, K, rng=np.random.default_rng(seed + 50), **PAPER_CFG)
    return fit, np.array(tr.calls), np.array(tr.vals)


def _race(args):
    name, t, library = args
    seed = SEED_BASE + 100 + t
    f = objective(name, build_channel(seed))
    return np.stack([executor(f, th, seed + 7000)[0] for th in library])


def run_trace(name="sumrate", workers=8):
    t0 = time.time()
    base = np.load(result_path(f"equal_channels_{name}.npz"))
    with ProcessPoolExecutor(workers) as ex:
        library = np.array(list(ex.map(_library_theta, [(name, s) for s in range(N_SOURCES)])))
        assert np.allclose(library, base["library"]), "library differs from the saved run"
        print(f"  library reproduced [{time.time() - t0:.0f}s]", flush=True)
        fresh = list(ex.map(_fresh_trace, [(name, t) for t in range(N_TARGETS)]))
        races = np.stack(list(ex.map(_race, [(name, t, library) for t in range(N_TARGETS)])))
    fit = np.array([x[0] for x in fresh])
    assert np.allclose(fit, base["fresh"]), "fresh differs from the saved run"
    lead = np.argmax(races[:, :, PROBE - 1], axis=1)
    assert np.allclose(races[np.arange(N_TARGETS), lead], base["conv_guard"])
    out = result_path(f"equal_channels_{name}_trace.npz")
    np.savez(out, fresh=fit, race=races, lead=lead,
             fresh_calls=np.concatenate([x[1] for x in fresh]),
             fresh_vals=np.concatenate([x[2] for x in fresh]),
             fresh_target=np.concatenate([np.full(len(x[1]), t) for t, x in enumerate(fresh)]))
    print(f"  wrote {out}  [{time.time() - t0:.0f}s]")
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "best_executor":
        run_best_executor(sys.argv[2] if len(sys.argv) > 2 else "sumrate")
    elif len(sys.argv) > 1 and sys.argv[1] == "trace":
        run_trace(sys.argv[2] if len(sys.argv) > 2 else "sumrate")
    else:
        run(sys.argv[1] if len(sys.argv) > 1 else "sumrate")
