"""RateModel - precomputed channel tables for fast closed-form rate evaluation.

Every matrix quantity in the rate expression is multiplied by a binary x, so it
is only ever needed at x = 1 and therefore depends on the channel alone, not on
the candidate solution. Precomputing them once per realization turns an
objective evaluation into O(K^2 S + K M) arithmetic: measured 0.09 ms instead of
170 ms, 780x faster, agreeing to machine precision with the literal loop.

Mirror of matlab/functions/build_rate_model.m"""

import os

import numpy as np

from .channel_params import ChannelParams


class RateModel:
    """Precomputed channel tables + fast closed-form rate evaluation.

    interference (added Monday 30/11/2026):
        "associated" - a receiver hears only the users associated with it: the model of
                       GECCO '24 Eqs. (6)-(7), TAES '25, TCOM '26. Default; every result up
                       to PROGRESS §34 uses it.
        "all"        - every user's uplink reaches every receiver (physical). Removes the
                       interferer-side factor x_k' from the three interference terms.
    The default comes from the environment variable METADE_INTERFERENCE.

    method (added Sunday 14/12/2026):
        "load"   - Algorithm 1 of main6: add up the load L_a of every AP first, then the
                   terrestrial interference of user k is sum_m xa[k,m] gamma1[m,k] L_m.
                   O(K M + K^2) per call. The satellite part is a K x K matrix times a vector.
        "matrix" - the K x K x M product used for every result up to 13/12/2026, O(K^2 M).
    Both give the same rates up to rounding: 238 of 239 stored OPS-DE / DE runs give the
    same 300-generation curve, the last one differs by 1e-7 (PROGRESS, 14/12/2026).
    Default "load" since 14/12/2026; METADE_EVAL=matrix reproduces old runs bit for bit."""

    INTERFERENCE = os.environ.get("METADE_INTERFERENCE", "associated")
    METHOD = os.environ.get("METADE_EVAL", "load")

    def __init__(self, ch: ChannelParams, interference=None, method=None):
        self.ch = ch
        self.interference = interference or self.INTERFERENCE
        if self.interference not in ("associated", "all"):
            raise ValueError(self.interference)
        self.method = method or self.METHOD
        if self.method not in ("load", "matrix"):
            raise ValueError(self.method)
        S, M, K = ch.num_sats, ch.num_aps, ch.num_ues
        N = ch.antennas_per_sat
        self.S, self.M, self.K, self.N = S, M, K, N
        self.P = ch.antennas_per_ap
        self.pt = ch.Pus * ch.tau
        self.scale = ch.B * (1.0 - ch.tau / ch.tauc)

        # ---- scalar MMSE at the APs, at x_mk = 1 ---------------------------
        beta = ch.BETAA                                        # (M, K)
        num_c = np.sqrt(ch.Pua * ch.tau) * beta
        den_c = ch.Pua * ch.tau * beta + ch.sigma2a
        c_mk = num_c / den_c
        self.gamma1 = num_c * c_mk                             # (M, K)

        # ---- satellite quantities, at x_k = 1 ------------------------------
        eye = np.eye(N)
        self.normh = np.zeros((K, S))
        self.trTheta = np.zeros((K, S))
        self.hh = np.zeros((K, K, S), dtype=complex)   # hh[kp, k] = h_kp^H h_k
        self.quadTh = np.zeros((K, K, S))              # |h_kp^H Theta_k h_kp|
        self.hRh = np.zeros((K, K, S))                 # |h_k^H R_kp h_k|
        self.trThR = np.zeros((K, K, S))               # |tr(Theta_k R_kp)|

        for sat in range(S):
            H = ch.LoS_Channels[:, :, sat]                     # (K, N)
            self.normh[:, sat] = np.real(np.einsum('kn,kn->k', H.conj(), H))
            self.hh[:, :, sat] = H.conj() @ H.T                # [kp, k]

            Theta = np.empty((K, N, N), dtype=complex)
            for k in range(K):
                R = ch.RAll[:, :, k, sat]
                Theta[k] = R @ np.linalg.inv(self.pt * R + ch.sigma2s * eye) @ R
                self.trTheta[k, sat] = np.real(np.trace(Theta[k]))

            for k in range(K):
                Th = Theta[k]
                hk = H[k]
                # |h_kp^H Theta_k h_kp| for every kp
                self.quadTh[k, :, sat] = np.abs(
                    np.einsum('pn,nm,pm->p', H.conj(), Th, H))
                # |h_k^H R_kp h_k| and |tr(Theta_k R_kp)| for every kp
                for kp in range(K):
                    Rkp = ch.RAll[:, :, kp, sat]
                    self.hRh[k, kp, sat] = abs(hk.conj() @ Rkp @ hk)
                    self.trThR[k, kp, sat] = abs(np.sum(Th * Rkp.T))

        # channel-only combinations used by rates(), formed once here
        self.coh_abs2 = np.abs(np.transpose(self.hh, (1, 0, 2)))     # |hh[kp, k]| as [k, kp, s]
        self.inc = self.pt * self.quadTh + self.hRh + self.pt * self.trThR
        self.gammaT = self.gamma1.T                                     # (K, M)
        self.betaT = ch.BETAA.T                                         # (K, M)
        if S == 1:      # beta_{kk'} of main6 Eq. (interf): coherent (k' != k) + incoherent
            b = self.coh_abs2[:, :, 0] ** 2
            np.fill_diagonal(b, 0.0)
            self.beta_sat = b + self.inc[:, :, 0]                       # (K, K)

    # ------------------------------------------------------------------
    def rates(self, association, power):
        """
        association : (K, S+M) binary — satellites in the first S columns
        power       : (K,) watts, already scaled by P_max
        returns     : (K,) rate in Mbps (B is in MHz)
        """
        ch = self.ch
        S, K, P, pt = self.S, self.K, self.P, self.pt
        xs = association[:, :S]                                # (K, S)
        xa = association[:, S:]                                # (K, M)

        # ---- desired signal, split by link type ----------------------------
        sat_part = np.einsum('ks,ks->k', xs, self.normh + pt * self.trTheta)
        ap_part = P * np.einsum('km,mk->k', xa, self.gamma1)
        DS = sat_part + ap_part

        # ---- noise: each link type carries its own variance ----------------
        noise = ch.sigma2s * sat_part + ch.sigma2a * ap_part

        # ---- interference ---------------------------------------------------
        if self.method == "load":
            return self._rate(power, DS, self._interference_load(xs, xa, power) + noise)
        if self.interference == "all":
            # every user k' reaches every receiver; only the receiver side (user k) is masked
            if S == 1:
                coh_mat = xs[:, :1] * self.coh_abs2[:, :, 0] ** 2
            else:       # coherent LoS adds across satellites before |.|^2
                coh_mat = np.abs(np.einsum('ks,pks->kp', xs, self.hh)) ** 2
            inc_mat = np.einsum('ks,kps->kp', xs, self.inc)
            np.fill_diagonal(coh_mat, 0.0)
            ter_mat = P * ((xa * self.gammaT) @ self.betaT.T)
            interference = (coh_mat + inc_mat + ter_mat) @ power
            return self._rate(power, DS, interference + noise)
        if S == 1:
            xs1 = xs[:, 0]
            xx = np.outer(xs1, xs1)                            # [k, kp]
            # coherent LoS, k' != k only
            coh_mat = xx * self.coh_abs2[:, :, 0] ** 2
            # incoherent terms, all k' including k
            inc_mat = xx * self.inc[:, :, 0]
        else:
            xx = xs[:, None, :] * xs[None, :, :]               # [k, kp, s]
            coh_mat = np.abs(np.einsum('kps,pks->kp', xx, self.hh)) ** 2
            inc_mat = np.einsum('kps,kps->kp', xx, self.inc)
        np.fill_diagonal(coh_mat, 0.0)

        # terrestrial, all k' including k:
        #   sum_m xa[k,m] xa[kp,m] gamma1[m,k] beta[m,kp]
        ter_mat = P * ((xa * self.gammaT) @ (xa * self.betaT).T)

        interference = (coh_mat + inc_mat + ter_mat) @ power   # (K,)
        return self._rate(power, DS, interference + noise)

    def _interference_load(self, xs, xa, power):
        """sum_k' q_k' I_kk' by main6 Eqs. (apload)-(interf_fast): O(K M + K^2)."""
        P = self.P
        if self.interference == "all":
            # receiver side masked only: every AP hears every user
            load = self.betaT.T @ power                                 # (M,)
            ter = P * (xa * self.gammaT) @ load
            if self.S == 1:
                sat = xs[:, 0] * (self.beta_sat @ power)
            else:
                coh = np.abs(np.einsum('ks,pks->kp', xs, self.hh)) ** 2
                np.fill_diagonal(coh, 0.0)
                sat = (coh + np.einsum('ks,kps->kp', xs, self.inc)) @ power
            return sat + ter
        load = (xa * self.betaT).T @ power                              # L_m, (M,)
        ter = P * (xa * self.gammaT) @ load
        if self.S == 1:
            z = xs[:, 0]
            sat = z * (self.beta_sat @ (z * power))
        else:           # coherent LoS adds across satellites before |.|^2: keep pairs
            xx = xs[:, None, :] * xs[None, :, :]
            coh = np.abs(np.einsum('kps,pks->kp', xx, self.hh)) ** 2
            np.fill_diagonal(coh, 0.0)
            sat = (coh + np.einsum('kps,kps->kp', xx, self.inc)) @ power
        return sat + ter

    def _rate(self, power, DS, denom):
        """SINR and rate (Mbps) from desired signal and interference-plus-noise."""
        K = self.K
        rate = np.zeros(K)
        ok = (power > 0) & (DS > 0) & (denom > 0)
        sinr = np.zeros(K)
        sinr[ok] = power[ok] * (DS[ok] ** 2) / denom[ok]
        rate[ok] = self.scale * np.log2(1.0 + sinr[ok])
        return rate
