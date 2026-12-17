"""Adapter: ABM_Epidemic (W. Rodriguez Valcarce, repository willyrv/ABM_Epidemic).

The constructor takes no seed. The WithSeed subclass only passes the seed argument on to
the Mesa mechanism (Model.__new__). Nothing is changed in the model.
"""
import importlib.util
import os

from .base import CACHE

# ABM_EPIDEMIC_REPO can point to the copy with the one-line correction (see the README)
REPO = os.environ.get("ABM_EPIDEMIC_REPO", os.path.join(CACHE, "repos", "abm-epidemic"))
_spec = importlib.util.spec_from_file_location("abm_epidemic_model", os.path.join(REPO, "ABM_epidemic_model", "model.py"))
model_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(model_mod)
agents_mod = model_mod

NAME = "abm_epidemic" + ("_corrected" if os.environ.get("ABM_EPIDEMIC_REPO") else "")
SERIES = "Infected"
STATES = ["Susceptibles", "Exposed", "Infected", "Recovered"]
POINTS = 120
PARAMS = [
    ("infection_rate", 0.05, 0.0, 0.25, False),
    ("first_infection_time", 10, 0.0, 50.0, True),
    ("incubation_period", 20, 0.0, 100.0, True),
    ("recover_period", 100, 0.0, 500.0, True),
]


class WithSeed(model_mod.EpidemicModel):
    def __init__(self, seed=None, **kw):
        super().__init__(**kw)


def build(params=None, seed=None, with_seed=True):
    if with_seed:
        return WithSeed(seed=seed, **(params or {}))
    return model_mod.EpidemicModel(**(params or {}))


def simulate(params, seed, points=POINTS, return_model=False, with_seed=True):
    m = build(params, seed, with_seed)  # the constructor already makes the initial collection
    for _ in range(points - 1):
        m.step()  # each step() already makes one collection
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    return (df, m) if return_model else df
