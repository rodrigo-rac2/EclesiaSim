"""Functions shared by the EclesiaSim experiments.

The path of the folder that holds agents.py and model.py comes as an argument.
The repository code is imported without changes.
"""
import random
import sys

import numpy as np


def import_model(code_path):
    if code_path not in sys.path:
        sys.path.insert(0, code_path)
    import model  # noqa: E402
    return model


def run(model_mod, seed, num_steps=120, **params):
    """Run one simulation with the same protocol as ga_calibration.py.

    Protocol: initial collection, then (num_steps - 1) times step() + collection.
    The seed is also applied to the global generators (random and numpy),
    because model.py builds the network with networkx without passing the model seed.
    """
    random.seed(seed)
    np.random.seed(seed)
    m = model_mod.EclesiaSimModel(seed=seed, **params)
    m.datacollector.collect(m)
    for _ in range(num_steps - 1):
        m.step()
        m.datacollector.collect(m)
    df = m.datacollector.get_model_vars_dataframe()
    df["MEMBERSHIP"] = df["ENTHUSIAST"] + df["DISCIPLE"]
    return df, m
