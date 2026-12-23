"""Square coverage area, APs and UEs dropped uniformly, satellite above centre.

Mirror of matlab/functions/default_topology.m"""

import numpy as np


def default_topology(num_sats=1, num_aps=10, num_ues=10, area_km=20.0, rng=None):
    """
    Drop APs and UEs uniformly in a square centred on the origin, and place the
    satellites at the fixed offsets used by the recovered
    Demo_Convergence_Rate.m.

    The satellites sit 200-400 km to the SIDE, not overhead - that sets the
    elevation angle and hence the slant range, so it matters.

    Mirror of matlab/Helpers/default_topology.m
    """
    rng = np.random.default_rng() if rng is None else rng
    half = area_km * 1e3 / 2.0
    ap_positions = rng.uniform(-half, half, size=(num_aps, 2))
    ue_positions = rng.uniform(-half, half, size=(num_ues, 2))
    h0 = 400e3
    all_sats = np.array([[300e3, 300e3, h0],
                         [200e3, 400e3, h0],
                         [400e3, 200e3, h0]])
    sat_positions = all_sats[:num_sats, :].copy()
    return sat_positions, ap_positions, ue_positions
