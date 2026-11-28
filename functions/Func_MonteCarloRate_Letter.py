"""Monte-Carlo reference for the closed form.

The combiner must be the MMSE channel ESTIMATE, not the true channel. Using
perfect CSI makes the two disagree by tens of percent.

Mirror of matlab/functions/Func_MonteCarloRate_Letter.m"""

import numpy as np

from .channel_params import ChannelParams


def monte_carlo_rate(association, power, ch: ChannelParams,
                     n_small=2000, rng=None, interference="all"):
    """
    interference (added Thursday 26/11/2026):
        "all"        - every user's signal reaches every receiver (physical; default,
                       the original behaviour);
        "associated" - a receiver is reached only by the users associated with it,
                       the received-signal model of GECCO '24 / TAES '25 that the
                       closed form (RateModel.rates) implements. The two agree only
                       under full association.

    Monte-Carlo reference, following Func_MonteCarloRate_Letter.m.

    The combiner is the MMSE channel ESTIMATE, not the true channel — that is
    what GEstMatrixS / GEstMatrixA hold in the MATLAB. Getting this wrong makes
    the Monte Carlo disagree with the closed form by tens of percent.

        satellite : y_k = sqrt(Pus tau) gtilde_k + w,   w ~ CN(0, sigma_s^2 I)
                    ghat_k = hbar_k + sqrt(Pus tau) R_k Phi_k y_k
        AP        : y_mk = sqrt(Pua tau) g_mk + w,      w ~ CN(0, sigma_a^2 I)
                    ghat_mk = c_mk y_mk

        z_kk' = ghat_k^H g_k'
        Num_k = p_k |E[z_kk]|^2
        Den_k = sum_k' p_k' E[|z_kk'|^2] + E[|ghat_k^H n|^2] - Num_k
    """
    rng = np.random.default_rng() if rng is None else rng
    if interference not in ("all", "associated"):
        raise ValueError(interference)
    masked = interference == "associated"
    S, M, K = ch.num_sats, ch.num_aps, ch.num_ues
    N, P = ch.antennas_per_sat, ch.antennas_per_ap
    xs, xa = association[:, :S], association[:, S:]
    pt_s = ch.Pus * ch.tau
    pt_a = ch.Pua * ch.tau
    eye = np.eye(N)

    # square roots of R, and the MMSE filters sqrt(pt) R Phi
    Rsqrt = np.empty((K, N, N, S), dtype=complex)
    Filt = np.empty((K, N, N, S), dtype=complex)
    for sat in range(S):
        for k in range(K):
            R = ch.RAll[:, :, k, sat]
            w, V = np.linalg.eigh((R + R.conj().T) / 2)
            Rsqrt[k, :, :, sat] = V @ np.diag(np.sqrt(np.clip(w.real, 0, None)))
            Phi = np.linalg.inv(pt_s * R + ch.sigma2s * eye)
            Filt[k, :, :, sat] = np.sqrt(pt_s) * R @ Phi

    # AP MMSE scalar filter c_mk
    c_mk = np.sqrt(pt_a) * ch.BETAA / (pt_a * ch.BETAA + ch.sigma2a)   # (M, K)

    z_mean = np.zeros(K, dtype=complex)
    z_sq = np.zeros((K, K))
    noise_acc = np.zeros(K)

    for _ in range(n_small):
        # ---- true channels ---------------------------------------------
        g_sat = np.empty((K, N, S), dtype=complex)
        ghat_sat = np.empty((K, N, S), dtype=complex)
        for sat in range(S):
            Z = (rng.standard_normal((K, N)) + 1j * rng.standard_normal((K, N))) / np.sqrt(2)
            W = (rng.standard_normal((K, N)) + 1j * rng.standard_normal((K, N))) / np.sqrt(2)
            for k in range(K):
                gt = Rsqrt[k, :, :, sat] @ Z[k]                 # NLoS part
                g_sat[k, :, sat] = ch.LoS_Channels[k, :, sat] + gt
                y = np.sqrt(pt_s) * gt + np.sqrt(ch.sigma2s) * W[k]
                ghat_sat[k, :, sat] = ch.LoS_Channels[k, :, sat] + Filt[k, :, :, sat] @ y

        Z = (rng.standard_normal((K, M, P)) + 1j * rng.standard_normal((K, M, P))) / np.sqrt(2)
        W = (rng.standard_normal((K, M, P)) + 1j * rng.standard_normal((K, M, P))) / np.sqrt(2)
        g_ap = np.sqrt(ch.BETAA.T)[:, :, None] * Z              # (K, M, P)
        y_ap = np.sqrt(pt_a) * g_ap + np.sqrt(ch.sigma2a) * W
        ghat_ap = c_mk.T[:, :, None] * y_ap                     # (K, M, P)

        # ---- combine ----------------------------------------------------
        for k in range(K):
            z = np.zeros(K, dtype=complex)
            nrm_s = 0.0
            nrm_a = 0.0
            for sat in range(S):
                if not xs[k, sat]:
                    continue
                u = ghat_sat[k, :, sat]
                z += (g_sat[:, :, sat] @ u.conj()) * (xs[:, sat] if masked else 1.0)
                nrm_s += np.real(np.vdot(u, u))
            for m in range(M):
                if not xa[k, m]:
                    continue
                u = ghat_ap[k, m, :]
                z += (g_ap[:, m, :] @ u.conj()) * (xa[:, m] if masked else 1.0)
                nrm_a += np.real(np.vdot(u, u))
            z_mean[k] += z[k]
            z_sq[k, :] += np.abs(z) ** 2
            noise_acc[k] += ch.sigma2s * nrm_s + ch.sigma2a * nrm_a

    z_mean /= n_small
    z_sq /= n_small
    noise_acc /= n_small

    rate = np.zeros(K)
    for k in range(K):
        num = power[k] * abs(z_mean[k]) ** 2
        den = float(np.sum(power * z_sq[k, :])) + noise_acc[k] - num
        if num > 0 and den > 0:
            rate[k] = ch.B * (1 - ch.tau / ch.tauc) * np.log2(1 + num / den)
    return rate
