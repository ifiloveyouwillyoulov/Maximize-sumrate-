"""Demo_Convergence_Rate_Current - Demo_Convergence_Rate with the `current`
base vector (bl, br = 4) added to the Evolver's search space, as in the MetaDE
paper (DE/bl-to-br/dn/cs with bl, br in {rand, best, pbest, current}).

Same seeds, budget and transfer policy as Demo_Convergence_Rate, so the GA/HGA
curves are identical and only MetaDE can differ. Writes
convergence_sumrate_current.{npz,png}.
"""

from contextlib import contextmanager

import numpy as np

from ..alg import Alg_MetaDE_Core as core
from . import Demo_Convergence_Rate

THETA_UB_CURRENT = np.array([0.95, 1.0, 4, 4, 3, 3])


@contextmanager
def theta_upper_bound(ub):
    old = core.THETA_UB
    core.THETA_UB = np.asarray(ub, dtype=float)
    try:
        yield
    finally:
        core.THETA_UB = old


def run(**kwargs):
    with theta_upper_bound(THETA_UB_CURRENT):
        return Demo_Convergence_Rate.run(suffix="_current", **kwargs)


if __name__ == "__main__":
    run()
