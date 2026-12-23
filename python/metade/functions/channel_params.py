"""ChannelParams - mirror of the MATLAB `channel_params` struct."""

from dataclasses import dataclass

import numpy as np


@dataclass
class ChannelParams:
    """Mirror of the MATLAB `channel_params` struct."""
    BETAA: np.ndarray          # (M, K)   large-scale fading AP <-> UE
    BETAS: np.ndarray          # (S, K)   large-scale fading SAT <-> UE (LoS+NLoS)
    BETAS_NLoS: np.ndarray     # (S, K)   NLoS part only
    RAll: np.ndarray           # (N, N, K, S) spatial correlation matrices
    LoS_Channels: np.ndarray   # (K, N, S) LoS steering channels
    sigma2a: float
    sigma2s: float
    Pua: float
    Pus: float
    B: float                   # MHz
    tau: int
    tauc: int
    antennas_per_ap: int
    # extras kept for convenience (not in the MATLAB struct)
    num_sats: int = 0
    num_aps: int = 0
    num_ues: int = 0
    antennas_per_sat: int = 0
