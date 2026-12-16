"""Control adapter: EclesiaSim in its original version (tag original-version).

It checks that common/ga_common.py reproduces the numbers of Table 2 of the paper.
The code is extracted from the authors' repository with git archive and written to the cache
folder with the English names by tools/translate_model_source.py (see the README).
"""
import os
import sys

from .base import CACHE

sys.path.insert(0, os.path.join(CACHE, "eclesiasim-original-version", "eclesiasim"))
import model as model_mod  # noqa: E402

NAME = "eclesiasim_original"
SERIES = "MEMBERSHIP"
POINTS = 120
PARAMS = [
    ("beta", 0.05, 0.001, 0.20, False),
    ("tau", 12, 1.0, 60.0, True),
    ("delta", 3, 1.0, 10.0, True),
    ("initial_proportion", 0.05, 0.01, 0.25, False),
    ("p_exit", 0.01, 0.0, 0.05, False),
]


def simulate(params, seed, points=POINTS):
    m = model_mod.EclesiaSimModel(num_agents=1000, network_topology="small-world", seed=seed, **params)
    m.datacollector.collect(m)
    for _ in range(points - 1):
        m.step()
        m.datacollector.collect(m)
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    df["MEMBERSHIP"] = df["ENTHUSIAST"] + df["DISCIPLE"]
    return df
