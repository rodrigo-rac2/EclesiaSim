"""Adapter: COVID-Agent-Based-Model (M. M. Bailey), with the mesa_SIR 0.0.3 package.

The model reads the parameters from the model_params.parameters dictionary and the constructor
takes no arguments. The adapter updates the dictionary before building the model.
The WithSeed subclass only passes the seed argument on to the Mesa mechanism (Model.__new__).
"""
import os
import sys

from .base import CACHE

REPO = os.path.join(CACHE, "repos", "covid-abm")
sys.path.insert(0, REPO)

import agent as agents_mod  # noqa: E402
import model as model_mod  # noqa: E402
import model_params  # noqa: E402

DEFAULT = dict(model_params.parameters)
NAME = "covid_abm"
SERIES = "infected"
STATES = ["susceptible", "infected", "recovered", "dead"]
POINTS = DEFAULT["steps"] + 1  # 90 steps, 91 points
PARAMS = [
    ("ptrans", 0.25, 0.0, 1.0, False),
    ("I0", 0.01, 0.0, 0.05, False),
    ("progression_period", 3, 0.0, 15.0, False),
    ("progression_sd", 2, 0.0, 10.0, False),
    ("reinfection_rate", 0.0, 0.0, 0.05, False),
    ("death_rate", 0.0193, 0.0, 0.0965, False),
    ("recovery_days", 21, 0.0, 105.0, False),
    ("recovery_sd", 7, 0.0, 35.0, False),
    ("severe", 0.18, 0.0, 0.9, False),
]


class WithSeed(model_mod.COVID_model):
    def __init__(self, seed=None):
        super().__init__()


def build(params=None, seed=None, with_seed=True):
    model_params.parameters.clear()
    model_params.parameters.update(DEFAULT)
    model_params.parameters.update(params or {})
    return WithSeed(seed=seed) if with_seed else model_mod.COVID_model()


def simulate(params, seed, points=POINTS, return_model=False, with_seed=True):
    m = build(params, seed, with_seed)  # the constructor already makes the initial collection
    for _ in range(points - 1):
        m.step()  # each step() already makes one collection
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    return (df, m) if return_model else df
