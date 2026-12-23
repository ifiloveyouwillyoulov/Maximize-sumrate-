"""Threshold continuous [0,1] values into {0,1} at 0.5.

Mirror of matlab/functions/convert_binary.m"""

import numpy as np


def convert_binary(values, threshold=0.5):
    """Threshold continuous [0,1] values into {0,1}."""
    return (np.asarray(values, dtype=float) >= threshold).astype(float)
