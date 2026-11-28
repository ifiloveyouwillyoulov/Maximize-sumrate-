"""Closed-form achievable uplink rate.

Ported from the recovered GECCO sources Func_C_Gamma_Letter.m and
Func_RateClosedForm_Letter.m, extended to S satellites, P antennas per AP and a
per-user association matrix.

Two details the paper draft gets wrong, both fixed here:
  1. the noise term is sigma_s^2*(satellite part of DS) + sigma_a^2*(AP part),
     NOT DS_k * sigma_s^2 / p_k;
  2. only the coherent line-of-sight interference term excludes k' = k.

Mirror of matlab/functions/Func_ClosedFormRate_Letter.m"""

import numpy as np

from .build_rate_model import RateModel
from .channel_params import ChannelParams


def Func_ClosedFormRate_Letter(rm, association, power):
    """Closed-form rate in Mbps (B is in MHz). Fast path."""
    return rm.rates(association, power)


def closed_form_rate_reference(association, power, ch: ChannelParams):
    """
    Literal transcription of Func_RateClosedForm_Letter.m (loop form), kept so
    the vectorised RateModel can be cross-checked. Slow — do not use in loops.
    """
    S, M, K = ch.num_sats, ch.num_aps, ch.num_ues
    N, P = ch.antennas_per_sat, ch.antennas_per_ap
    xs, xa = association[:, :S], association[:, S:]
    pt = ch.Pus * ch.tau
    eye = np.eye(N)

    num_c = np.sqrt(ch.Pua * ch.tau) * ch.BETAA
    gamma = num_c * (num_c / (ch.Pua * ch.tau * ch.BETAA + ch.sigma2a))

    Theta = np.empty((K, N, N, S), dtype=complex)
    for sat in range(S):
        for k in range(K):
            R = ch.RAll[:, :, k, sat]
            Theta[k, :, :, sat] = R @ np.linalg.inv(pt * R + ch.sigma2s * eye) @ R

    h = ch.LoS_Channels
    rate = np.zeros(K)
    for k in range(K):
        sat_part = 0.0
        for sat in range(S):
            if xs[k, sat]:
                sat_part += (np.real(np.vdot(h[k, :, sat], h[k, :, sat]))
                             + pt * np.real(np.trace(Theta[k, :, :, sat])))
        ap_part = P * float(np.sum(xa[k, :] * gamma[:, k]))
        DS = sat_part + ap_part
        denom = ch.sigma2s * sat_part + ch.sigma2a * ap_part

        for kp in range(K):
            pkp = power[kp]
            if kp != k:
                coh = 0.0 + 0.0j
                for sat in range(S):
                    if xs[k, sat] and xs[kp, sat]:
                        coh += np.vdot(h[kp, :, sat], h[k, :, sat])
                denom += pkp * abs(coh) ** 2
            for sat in range(S):
                if xs[k, sat] and xs[kp, sat]:
                    Th = Theta[k, :, :, sat]
                    hkp, hk = h[kp, :, sat], h[k, :, sat]
                    Rkp = ch.RAll[:, :, kp, sat]
                    denom += pkp * pt * abs(hkp.conj() @ Th @ hkp)
                    denom += pkp * abs(hk.conj() @ Rkp @ hk)
                    denom += pkp * pt * abs(np.trace(Th @ Rkp))
            denom += pkp * P * float(np.sum(xa[k, :] * xa[kp, :]
                                            * gamma[:, k] * ch.BETAA[:, kp]))

        if power[k] > 0 and DS > 0 and denom > 0:
            sinr = power[k] * DS ** 2 / denom
            rate[k] = float(np.real(ch.B * (1 - ch.tau / ch.tauc)
                                    * np.log2(1 + sinr)))
    return rate
