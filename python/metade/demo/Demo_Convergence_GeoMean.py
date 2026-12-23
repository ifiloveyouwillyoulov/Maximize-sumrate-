"""Demo_Convergence_GeoMean - Problem convergence, transfer OFF.

Mirror of matlab/Demo_Convergence_GeoMean.m
"""

from .Demo_Convergence_NewObjective import run as _run


def run(**kw):
    return _run("geomean", **kw)


if __name__ == "__main__":
    run()
