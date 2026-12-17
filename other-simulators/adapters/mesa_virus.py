"""Adapter: virus_on_network example distributed with Mesa.

The model is imported from the installed package (Mesa 3.5.4) or, with MESA_SOURCE pointing
to a clone of the repository, from the main branch. Nothing is changed in the model.
NUM_NODES comes from the VIRUS_NUM_NODES environment variable (simulator default: 10).
"""
import os
import sys

if os.environ.get("MESA_SOURCE"):
    sys.path.insert(0, os.environ["MESA_SOURCE"])

from mesa.examples.basic.virus_on_network import agents as agents_mod  # noqa: E402
from mesa.examples.basic.virus_on_network import model as model_mod  # noqa: E402

NUM_NODES = int(os.environ.get("VIRUS_NUM_NODES", "10"))
NAME = "mesa_virus" + ("" if NUM_NODES == 10 else f"_n{NUM_NODES}") + ("_main" if os.environ.get("MESA_SOURCE") else "")
SERIES = "Infected"
STATES = ["Susceptible", "Infected", "Resistant"]
POINTS = 120
# name, true value (default), lower bound, upper bound, integer
PARAMS = [
    ("virus_spread_chance", 0.4, 0.0, 1.0, False),
    ("virus_check_frequency", 0.4, 0.0, 1.0, False),
    ("recovery_chance", 0.3, 0.0, 1.0, False),
    ("gain_resistance_chance", 0.5, 0.0, 1.0, False),
    ("initial_outbreak_size", 1, 0.0, 5.0, True),
]


def build(params=None, seed=None):
    return model_mod.VirusOnNetwork(num_nodes=NUM_NODES, rng=seed, **(params or {}))


def simulate(params, seed, points=POINTS, return_model=False):
    m = build(params, seed)  # the constructor already makes the initial collection
    for _ in range(points - 1):
        m.step()  # each step() already makes one collection
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    return (df, m) if return_model else df
