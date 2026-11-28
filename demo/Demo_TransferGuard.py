"""Demo_TransferGuard - ablation of the per-instance transfer guard.

Blind transfer is safe at the median for both sum-rate and EE, but both have a
per-instance tail (worst pair loses 23-27 %), spread over every source theta.
Because the tail cannot be predicted per objective, the guard works per
instance:

    library  = theta* learned on k past realizations (built once)
    race     = run the k thetas on the new instance for `probe` generations,
               from the same initial population and random stream
    continue = keep the leader and run it to the full budget

Arms, all on the same target realization and the same Stage-2 seed:

    fresh         Evolver on the target + Executor   (MetaDE without transfer)
    blind         one theta* from another realization (transfer, no guard)
    guard k/probe race of k library thetas, leader continued
    best-of-k     k full Executor runs, keep the best  (guard with probe = G)

Reuses the thetas and seeds of Demo_BlindTransferLoss, so no Evolver is rerun
and the blind arm reproduces blind_transfer_<objective>.npz exactly. GA/HGA
come from convergence_<objective>.npz, which uses the same channel seeds.
Loss is 100 (fresh - arm) / |fresh| per target, lower is better.
"""

import json
import os
import time
from itertools import product

import numpy as np

from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, build_channel
from .Demo_BlindTransferLoss import _matched_executor
from .Plot_Convergence_FE import stage1_calls

SEED0 = {"sumrate": 100, "ee": 200}


def _curves(objective, generations, pop_size):
    """Executor curve for every (source theta, target) pair, matched seeds."""
    d = np.load(result_path(f"blind_transfer_{objective}.npz"))
    thetas, n = d["thetas"], d["thetas"].shape[0]
    seed0 = SEED0[objective]
    dim = K * (S + M + 1)
    conv = np.zeros((n, n, generations))
    t0 = time.time()
    for target in range(n):
        f = make_objective(objective, build_channel(seed0 + target), PMAX)
        for source in range(n):
            _, conv[source, target] = _matched_executor(
                f, dim, generations, pop_size, thetas[source],
                seed0 + 100000 + target)
        print(f"  target {target + 1}/{n}  [{time.time() - t0:.0f}s]", flush=True)
    stored = d["transferred_fitness"]
    assert np.allclose(conv[:, :, -1], stored), "does not reproduce blind benchmark"
    return conv


def _stats(loss):
    loss = np.asarray(loss)
    return {"mean": float(loss.mean()), "median": float(np.median(loss)),
            "p90": float(np.percentile(loss, 90)), "worst": float(loss.max()),
            "frac_gt5": float((loss > 5).mean())}


def run(objectives=("sumrate", "ee"), generations=300, pop_size=20,
        ks=(3, 5), probes=(10, 30), draws=200, seed=7):
    s1 = stage1_calls()
    stage2 = pop_size * (generations + 1)
    out = {}
    for obj in objectives:
        print(f"=== Transfer guard ablation: {obj} ===")
        conv = _curves(obj, generations, pop_size)
        n = conv.shape[0]
        final = conv[:, :, -1]
        fresh = np.diag(final)
        loss = 100.0 * (fresh[None, :] - final) / np.abs(fresh)[None, :]
        rng = np.random.default_rng(seed)

        arms = {"fresh": {"loss": np.zeros(n), "calls_per_run": s1 + stage2,
                          "one_time_calls": 0}}
        off = ~np.eye(n, dtype=bool)
        arms["blind"] = {"loss": loss[off], "calls_per_run": stage2,
                         "one_time_calls": s1}
        for k, probe in product(ks, list(probes) + [generations]):
            picked = []
            for target in range(n):
                pool = np.array([s for s in range(n) if s != target])
                for _ in range(draws):
                    lib = rng.choice(pool, size=k, replace=False)
                    lead = lib[int(np.argmax(conv[lib, target, probe - 1]))]
                    picked.append(loss[lead, target])
            name = (f"best-of-{k}" if probe == generations
                    else f"guard k={k} probe={probe}")
            calls = (k * stage2 if probe == generations else
                     k * pop_size * (probe + 1) + pop_size * (generations - probe))
            arms[name] = {"loss": np.array(picked), "calls_per_run": calls,
                          "one_time_calls": k * s1}

        c = np.load(result_path(f"convergence_{obj}.npz"))
        for alg in ("GA", "HGA"):
            arms[alg] = {"loss": 100.0 * (fresh - c[f"best_{alg}"]) / np.abs(fresh),
                         "calls_per_run": stage2, "one_time_calls": 0}

        print(f"  {'arm':22s} {'mean':>7s} {'median':>7s} {'p90':>7s} {'worst':>7s}"
              f" {'>5%':>5s} {'calls/run':>10s} {'one-time':>10s}")
        summary = {}
        for name, a in arms.items():
            st = _stats(a["loss"])
            st.update(calls_per_run=int(a["calls_per_run"]),
                      one_time_calls=int(a["one_time_calls"]))
            summary[name] = st
            print(f"  {name:22s} {st['mean']:7.2f} {st['median']:7.2f} {st['p90']:7.2f}"
                  f" {st['worst']:7.2f} {100 * st['frac_gt5']:4.0f}%"
                  f" {st['calls_per_run']:>10,} {st['one_time_calls']:>10,}")
        out[obj] = summary
        np.savez(result_path(f"transfer_guard_{obj}.npz"), conv=conv)

    with open(result_path("transfer_guard.json"), "w",
              encoding="utf-8") as handle:
        json.dump(out, handle, indent=2)
    return out


if __name__ == "__main__":
    run()
