"""Channel generation - direct port of the recovered Helpers/generatechannel.m

Every constant, every formula and the order of operations follow the original;
only MATLAB 1-based indexing is translated.

Mirror of matlab/functions/generatechannel.m"""

import numpy as np
from scipy.special import jv

from .channel_params import ChannelParams
from .find_dimensions import find_dimensions


def generate_channel(num_sats, num_aps, num_ues,
                     antennas_per_sat, antennas_per_ap,
                     sat_positions, ap_positions, ue_positions,
                     power_fmax, rng=None, ap_pathloss="uma_r14") -> ChannelParams:
    """
    Port of generatechannel.m

    ap_pathloss : "uma_r14" (default) - 3GPP UMa NLOS at fc, exactly as the
                  recovered code and SourceCode-gecco/EAs/Rate.m;
                  "umi_2ghz" - PL = 128.1 + 37.6 log10(d_km), the terrestrial
                  model of GECCO '26 (QPSO-DE), no frequency term.

    sat_positions : (S, 3) in metres, third column is the altitude used by cart2sph
    ap_positions  : (M, 2) in metres
    ue_positions  : (K, 2) in metres
    """
    rng = np.random.default_rng() if rng is None else rng

    # ---------------- System parameters (unchanged from MATLAB) -------------
    f = 20000.0                       # MHz
    fc = f / 1e3                      # GHz
    lambda_wave = 3e8 / (fc * 1e9)    # m
    dH = lambda_wave                  # antenna spacing
    MH, MV = find_dimensions(antennas_per_sat)
    B = 100.0                         # MHz
    tau = num_ues                     # orthogonal pilots
    tauc = 10000                      # coherence block length

    hbs = 35.0        # AP height, m
    hut = 1.5         # user height, m
    h = 5.0           # average building height, m
    W = 20.0          # average street width, m
    L1 = (161.04 - 7.1 * np.log10(W) + 7.5 * np.log10(h)
          - (24.37 - 3.7 * (h / hbs) ** 2) * np.log10(hbs)
          - (3.2 * (np.log10(hut) ** 2) - 4.97)
          - (43.42 - 3.1 * np.log10(hbs)) * 3)

    GA_gain = 5.0     # AP antenna gain, dBi
    GSRX = 26.9       # satellite receive gain, dBi
    NFA = 7.0         # AP noise figure
    NFS = 1.2         # satellite noise figure
    Pua = power_fmax  # uplink power towards APs
    Pus = power_fmax  # uplink power towards satellite
    StepVal = 1e19    # global scaling that keeps the arithmetic well conditioned

    sigma2a = StepVal * (10 ** ((-203.975 + 10 * np.log10(B * 1e6) + NFA) / 10)) \
        / (10 ** (2 * GA_gain / 10))
    sigma2s = StepVal * (10 ** ((-203.975 + 10 * np.log10(B * 1e6) + NFS) / 10)) \
        / (10 ** ((GA_gain + GSRX) / 10))

    RE = 6371e3       # Earth radius, m
    h0 = 400e3        # satellite altitude, m

    sigma_shds = 2.7  # satellite shadow fading, dB
    xi = ((15 * np.pi) / 180) ** 2
    sigmav1 = xi
    KRician = 6.8

    # ---------------- Allocation --------------------------------------------
    BETAA = np.zeros((num_aps, num_ues))
    BETAS = np.zeros((num_sats, num_ues))
    BETAS_NLoS = np.zeros((num_sats, num_ues))
    RAll = np.zeros((antennas_per_sat, antennas_per_sat, num_ues, num_sats),
                    dtype=complex)
    LoS_Channels = np.zeros((num_ues, antennas_per_sat, num_sats), dtype=complex)

    # ---------------- AP <-> UE fading (Rayleigh, 3GPP UMa path loss) -------
    # WARNING (08/11/2026) - this is 3GPP UMa NLOS, TR 36.814 (Release 14),
    # evaluated at fc = 20 GHz.  It is a faithful port of
    # SourceCode-gecco/EAs/Rate.m:76, but TR 36.814 is only valid for 2-6 GHz.
    # At 20 GHz it costs ~23 dB more than the UMi model
    # PL = 128.1 + 37.6*log10(d_km) that the same group uses in GECCO '26,
    # which is why the AP link SNR has a median of -36 dB (PROGRESS section 29).
    # Do NOT change the default - every stored result depends on it.
    # NOTE (14/12/2026) - the formula is in fact 3GPP TR 38.901 / ITU-R M.2135 RMa NLOS
    # (rural macro; W = 20 m, h = 5 m, hBS = 35 m, hUT = 1.5 m), whose 3GPP footnote gives
    # 0.8 GHz < fc < 30 GHz, so 20 GHz is inside the 3GPP range. Differences from the
    # standard: log10(hut) instead of log10(11.75*hut) (+4.87 dB loss), 2D distance, no
    # max() with the LOS curve. The "~23 dB" above compares with a 2 GHz model.
    # See docs/RUI_RO_CAN_SUA.md (R1, 14/12/2026).
    # The alternative is selected with `ap_pathloss` (docs/RUI_RO_CAN_SUA.md, R1).
    if ap_pathloss not in ("uma_r14", "umi_2ghz"):
        raise ValueError(f"unknown ap_pathloss {ap_pathloss!r}")
    for ue in range(num_ues):
        for ap in range(num_aps):
            d = np.linalg.norm(ap_positions[ap, :] - ue_positions[ue, :])
            if ap_pathloss == "uma_r14":
                betadB = (-L1 - 20 * np.log10(fc)
                          - (43.42 - 3.1 * np.log10(hbs)) * np.log10(d))
            else:
                betadB = -(128.1 + 37.6 * np.log10(d / 1e3))
            BETAA[ap, ue] = StepVal * 10 ** (betadB / 10)

    # ---------------- Satellite <-> UE (Rician + spatial correlation) -------
    for sat in range(num_sats):
        for ue in range(num_ues):
            dx = sat_positions[sat, 0] - ue_positions[ue, 0]
            dy = sat_positions[sat, 1] - ue_positions[ue, 1]
            dz = sat_positions[sat, 2]
            # MATLAB cart2sph(x, y, z)
            azimuth = np.arctan2(dy, dx)
            elevation = np.arctan2(dz, np.hypot(dx, dy))

            d = (np.sqrt((RE ** 2) * (np.sin(elevation) ** 2) + h0 ** 2
                         + 2 * RE * h0) - RE * np.sin(elevation))
            betadB = (-32.45 - 20 * np.log10(fc) - 20 * np.log10(d)
                      + sigma_shds * rng.standard_normal())

            phik = (np.pi / 32) * rng.random()
            temp = 10 * np.pi * np.sin(phik)
            if temp == 0.0:
                val = 1.0          # limit of 4|J1(x)/x|^2 as x -> 0
            else:
                val = 4 * abs(jv(1, temp) / temp) ** 2

            BETAS[sat, ue] = StepVal * val * 10 ** (betadB / 10)
            BETAS_NLoS[sat, ue] = BETAS[sat, ue] / (KRician + 1)

            kSvec = np.array([np.cos(azimuth) * np.cos(elevation),
                              np.sin(azimuth) * np.cos(elevation),
                              np.sin(elevation)]) * (2 * np.pi / lambda_wave)

            hbarrdk = np.zeros(antennas_per_sat, dtype=complex)
            for n in range(antennas_per_sat):
                um = np.array([0.0, (n % MH) * dH, (n // MH) * dH])
                hbarrdk[n] = np.exp(1j * (kSvec @ um))

            LoS_Channels[ue, :, sat] = np.sqrt(
                (KRician / (KRician + 1)) * BETAS[sat, ue]) * hbarrdk

            # --- spatial correlation: Gaussian local scattering -------------
            corr_el = np.zeros((MV, MV), dtype=complex)
            for m1 in range(MV):
                for m2 in range(MV):
                    t1 = 1j * (2 * np.pi * dH / lambda_wave) * (m2 - m1) * np.cos(elevation)
                    t2 = (-0.5 * ((xi * 2 * np.pi * dH / lambda_wave) ** 2)
                          * ((m2 - m1) ** 2) * (np.sin(elevation) ** 2))
                    corr_el[m1, m2] = np.exp(t1) * np.exp(t2)

            corr_az = np.zeros((MH, MH), dtype=complex)
            for n1 in range(MH):
                for n2 in range(MH):
                    D2 = (2 * np.pi * dH / lambda_wave) * (n2 - n1) * np.sin(elevation)
                    D3 = (xi * 2 * np.pi * dH / lambda_wave) * (n2 - n1) * np.cos(elevation)
                    sigmatilde = np.sin(elevation) * sigmav1
                    D5 = (D3 ** 2 * sigmav1 ** 2) + 1
                    v1 = -((D3 ** 2) * (np.cos(azimuth) ** 2)) / (2 * D5)
                    v2 = 1j * D2 * np.cos(azimuth) / D5
                    v3 = -0.5 * ((D2 * sigmatilde) ** 2) / D5
                    corr_az[n1, n2] = np.exp(v1) * np.exp(v2) * np.exp(v3) / np.sqrt(D5)

            RAll[:, :, ue, sat] = np.kron(corr_el, corr_az) * BETAS_NLoS[sat, ue]

    return ChannelParams(
        BETAA=BETAA, BETAS=BETAS, BETAS_NLoS=BETAS_NLoS,
        RAll=RAll, LoS_Channels=LoS_Channels,
        sigma2a=sigma2a, sigma2s=sigma2s, Pua=Pua, Pus=Pus,
        B=B, tau=tau, tauc=tauc, antennas_per_ap=antennas_per_ap,
        num_sats=num_sats, num_aps=num_aps, num_ues=num_ues,
        antennas_per_sat=antennas_per_sat,
    )
