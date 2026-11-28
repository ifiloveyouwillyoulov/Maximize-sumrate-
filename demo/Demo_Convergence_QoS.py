"""Demo_Convergence_QoS - Problem convergence, transfer OFF.

Mirror of matlab/Demo_Convergence_QoS.m
"""

from .Demo_Convergence_NewObjective import run as _run


def run(**kw):
    return _run("qos", **kw)


if __name__ == "__main__":
    run()
