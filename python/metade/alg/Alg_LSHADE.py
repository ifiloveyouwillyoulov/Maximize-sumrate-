"""L-SHADE (Tanabe & Fukunaga, CEC 2014), for maximisation on [0, 1]^D (Thursday 10/12/2026).

SHADE with linear population size reduction:
  - success-history memories M_F, M_CR of size H (initial 0.5); CR_i ~ N(M_CR[r], 0.1) clipped to
    [0, 1] (CR = 0 if the memory slot is terminal), F_i ~ Cauchy(M_F[r], 0.1), regenerated while
    F <= 0, truncated to 1;
  - current-to-pbest/1 with archive: v = x_i + F (x_pbest - x_i) + F (x_r1 - x_r2), pbest from the
    best max(2, round(p N)), r1 from P, r2 from P u A, all distinct;
  - bounds: a coordinate outside [0, 1] is set halfway between the bound and the parent value;
  - binomial crossover with j_rand; the trial replaces the parent if its score is at least as high;
    strict improvements feed S_F, S_CR (weights = improvement) and send the parent to the archive;
  - memories: weighted Lehmer mean for F and CR (CR slot becomes terminal if max S_CR = 0);
  - population size N(nfe) = round(N_init + (N_min - N_init) nfe / max_nfe); the worst members go,
    the archive is cut at round(r_arc N) at random.
Defaults of the CEC 2014 paper: H = 6, p = 0.11, r_arc = 2.6, N_min = 4. N_init is set by the caller
(18 D in the paper; here D is up to 30,600, so the caller uses a population comparable to the
other algorithms).

Returns (best_gene, best_score, best_so_far_per_evaluation).
"""

import numpy as np


def run_lshade(f, init_pop, max_nfe, rng, n_min=4, H=6, p=0.11, r_arc=2.6):
    pop = np.array(init_pop, dtype=float)
    n_init, d = pop.shape
    fit = np.array([f(x) for x in pop])
    trace = list(np.maximum.accumulate(fit))
    nfe = n_init
    MF, MCR = np.full(H, 0.5), np.full(H, 0.5)
    term = np.zeros(H, bool)                       # terminal CR slot
    k = 0
    arch = np.empty((0, d))
    while nfe < max_nfe:
        n = len(pop)
        r = rng.integers(H, size=n)
        cr = np.where(term[r], 0.0, np.clip(rng.normal(MCR[r], 0.1), 0.0, 1.0))
        F = np.empty(n)
        for i in range(n):
            v = 0.0
            while v <= 0.0:
                v = MF[r[i]] + 0.1 * np.tan(np.pi * (rng.random() - 0.5))
            F[i] = min(v, 1.0)
        order = np.argsort(-fit)
        npb = max(2, int(round(p * n)))
        union = np.vstack([pop, arch]) if len(arch) else pop
        trials = np.empty_like(pop)
        for i in range(n):
            pb = pop[order[rng.integers(npb)]]
            r1 = rng.integers(n)
            while r1 == i:
                r1 = rng.integers(n)
            r2 = rng.integers(len(union))
            while r2 == i or r2 == r1:
                r2 = rng.integers(len(union))
            v = pop[i] + F[i] * (pb - pop[i]) + F[i] * (pop[r1] - union[r2])
            lo, hi = v < 0.0, v > 1.0
            v[lo] = pop[i][lo] / 2.0
            v[hi] = (1.0 + pop[i][hi]) / 2.0
            mask = rng.random(d) <= cr[i]
            mask[rng.integers(d)] = True
            trials[i] = np.where(mask, v, pop[i])
        n_eval = min(n, max_nfe - nfe)
        sF, sCR, dlt, old = [], [], [], []
        for i in range(n_eval):
            tf = f(trials[i])
            nfe += 1
            trace.append(max(trace[-1], tf))
            if tf >= fit[i]:
                if tf > fit[i]:
                    sF.append(F[i]); sCR.append(cr[i]); dlt.append(tf - fit[i]); old.append(pop[i].copy())
                pop[i], fit[i] = trials[i], tf
        if old:
            arch = np.vstack([arch, np.array(old)])
        if sF:
            w = np.array(dlt) / np.sum(dlt)
            sF, sCR = np.array(sF), np.array(sCR)
            MF[k] = np.sum(w * sF ** 2) / np.sum(w * sF)
            if term[k] or sCR.max() == 0.0:
                term[k] = True
            else:
                MCR[k] = np.sum(w * sCR ** 2) / np.sum(w * sCR)
            k = (k + 1) % H
        n_new = int(round(n_init + (n_min - n_init) * nfe / max_nfe))
        if n_new < n:
            keep = np.argsort(-fit)[:n_new]
            pop, fit = pop[keep], fit[keep]
        a_max = int(round(r_arc * len(pop)))
        if len(arch) > a_max:
            arch = arch[rng.choice(len(arch), a_max, replace=False)]
    b = int(np.argmax(fit))
    return pop[b].copy(), float(fit[b]), np.array(trace[:max_nfe])
