"""MMSE channel-estimation matrices used by the closed-form rate model."""

import numpy as np


def Func_C_Gamma_Letter(num_aps, antennas_per_sat, num_ues, num_sats,
                        antennas_per_ap, Pua, Pus, tau, BETAA, RAll,
                        sigma2a, sigma2s, association):
    """Port of MATLAB ``Func_C_Gamma_Letter``.

    Returns ``(CMatrixA, GammaMatrixA, PhiMatrixS, PhiMatrixA)`` with shapes
    ``(M,K)``, ``(M,K)``, ``(N,N,K,S)`` and ``(P,P,M,K)`` respectively.
    """
    association = np.asarray(association, dtype=float)
    BETAA = np.asarray(BETAA, dtype=float)
    RAll = np.asarray(RAll, dtype=complex)
    C = np.zeros((num_aps, num_ues))
    gamma = np.zeros((num_aps, num_ues))
    phi_s = np.zeros((antennas_per_sat, antennas_per_sat, num_ues, num_sats), dtype=complex)
    phi_a = np.zeros((antennas_per_ap, antennas_per_ap, num_aps, num_ues), dtype=complex)
    eye_s = np.eye(antennas_per_sat)
    eye_a = np.eye(antennas_per_ap)

    for k in range(num_ues):
        for m in range(num_aps):
            assoc = association[k, num_sats + m]
            numerator = np.sqrt(Pua * tau) * BETAA[m, k] * assoc
            denominator = Pua * tau * BETAA[m, k] * assoc + sigma2a
            C[m, k] = numerator / denominator if denominator else 0.0
            gamma[m, k] = numerator * C[m, k]
            R_ap = BETAA[m, k] * eye_a
            phi_a[:, :, m, k] = np.linalg.inv(Pua * tau * R_ap + sigma2a * eye_a)

        for sat in range(num_sats):
            R = RAll[:, :, k, sat]
            phi_s[:, :, k, sat] = np.linalg.inv(
                Pus * tau * R * association[k, sat] + sigma2s * eye_s)

    return C, gamma, phi_s, phi_a
