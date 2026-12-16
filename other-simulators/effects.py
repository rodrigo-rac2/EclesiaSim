"""Measured effect of the findings on the output, with seeds 1 to 30 and default parameters.

Usage: python effects.py --sim abm_epidemic|covid_abm --output <folder>
abm_epidemic: run twice, the second time with ABM_EPIDEMIC_REPO pointing to the corrected copy.
"""
import argparse
import importlib
import json
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--sim", required=True)
ap.add_argument("--output", required=True)
a = ap.parse_args()
from adapters.base import stop_requested  # noqa: E402

ad = importlib.import_module(f"adapters.{a.sim}")


def run(s, **p):
    # the stop flag interrupts before each simulation, without writing partial results
    if stop_requested():
        sys.exit("STOP found")
    random.seed(s); np.random.seed(s)
    return ad.simulate(p, s)


def ms(v):
    return {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)), "min": float(np.min(v)), "max": float(np.max(v))}


def event_step(occurs):
    """First step at which the condition holds, or None when it holds at no step."""
    return int(occurs.idxmax()) if occurs.any() else None


def event_stats(steps):
    """Statistics only of the runs in which the event occurred; null when there is nothing to compute."""
    v = [p for p in steps if p is not None]
    r = {"runs": len(steps), "runs_in_which_it_occurred": len(v)}
    r.update({"mean": float(np.mean(v)) if v else None, "sd": float(np.std(v, ddof=1)) if len(v) > 1 else None,
              "min": float(np.min(v)) if v else None, "max": float(np.max(v)) if v else None})
    return r


out = {"sim": ad.NAME}
if a.sim == "abm_epidemic":
    dfs = [run(s) for s in range(1, 31)]
    out["final_cases_(100_minus_susceptibles)"] = ms([100 - d.Susceptibles.iloc[-1] for d in dfs])
    out["peak_infected"] = ms([d.Infected.max() for d in dfs])
    out["step_at_which_susceptibles_reach_zero"] = event_stats([event_step(d.Susceptibles == 0) for d in dfs])
    out["infected_at_step_119"] = ms([d.Infected.iloc[-1] for d in dfs])
    for rate in [0.0, 0.05, 0.5, 0.95, 1.0]:
        out[f"final_cases_with_infection_rate_{rate}"] = ms([100 - run(s, infection_rate=rate).Susceptibles.iloc[-1] for s in range(1, 11)])
if a.sim == "covid_abm":
    dfs = [run(s) for s in range(1, 31)]
    pop = 1000
    out["final_dead_over_population"] = ms([d.dead.iloc[-1] / pop for d in dfs])
    out["final_dead_over_ever_infected"] = ms([d.dead.iloc[-1] / (pop - d.susceptible.iloc[-1]) for d in dfs])
    out["documented_death_rate"] = 0.0193
    out["documented_severe"] = 0.18
    d1 = [run(s, ptrans=0.0, I0=1.0, severe=1.0) for s in range(1, 11)]
    out["dead_over_infected_with_all_infected_and_severe"] = ms([d.dead.iloc[-1] / pop for d in d1])
    d2 = [run(s, reinfection_rate=0.5) for s in range(1, 11)]
    out["largest_sum_of_states_with_reinfection_rate_0.5"] = ms([d[ad.STATES].sum(axis=1).max() for d in d2])
    d3 = [run(s, reinfection_rate=0.05) for s in range(1, 11)]
    out["largest_sum_of_states_with_reinfection_rate_0.05"] = ms([d[ad.STATES].sum(axis=1).max() for d in d3])
    d4 = [run(s, ptrans=0.0, death_rate=0.0, I0=0.2, recovery_days=21, recovery_sd=0) for s in range(1, 6)]
    out["first_collection_without_infected_with_recovery_days_21_and_sd_0"] = event_stats([event_step(d.infected == 0) for d in d4])
os.makedirs(a.output, exist_ok=True)
json.dump(out, open(os.path.join(a.output, f"effects_{ad.NAME}.json"), "w"), indent=2)
print(json.dumps(out, indent=2))
