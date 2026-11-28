"""Demo_Convergence_BackhaulCap - Problem convergence, transfer OFF.

Mirror of matlab/Demo_Convergence_BackhaulCap.m
"""

from .Demo_Convergence_NewObjective import run as _run


def run(**kw):
    return _run("backhaul", **kw)


if __name__ == "__main__":
    run()
