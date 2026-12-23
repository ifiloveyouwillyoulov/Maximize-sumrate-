"""find_dimensions(N) -> (MH, MV): factor the satellite array into the squarest
rectangle (N = 100 -> 10 x 10).

Mirror of matlab/functions/find_dimensions.m"""

import numpy as np


def find_dimensions(n_antennas: int):
    best = 1
    for f in range(1, int(np.sqrt(n_antennas)) + 1):
        if n_antennas % f == 0:
            best = f
    mh = n_antennas // best      # horizontal
    mv = best                    # vertical
    if mv > mh:
        mh, mv = mv, mh
    # prefer the squarest split
    root = int(np.sqrt(n_antennas))
    if n_antennas % root == 0:
        mh = mv = root if root * root == n_antennas else mh
        if root * root != n_antennas:
            mh, mv = n_antennas // root, root
    return mh, mv
