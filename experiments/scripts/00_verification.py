"""Basic verification: the model runs, how many agent sweeps each step() makes,
population conservation, reproducibility and the time of one simulation."""
import argparse, json, platform, random, sys, time
from importlib.metadata import version
import numpy as np
from common import import_model, run

ap = argparse.ArgumentParser()
ap.add_argument("--code", required=True)
ap.add_argument("--output", required=True)
a = ap.parse_args()
mod = import_model(a.code)

out = {"python": sys.version.split()[0], "platform": platform.platform(), "processor": platform.processor(),
       "versions": {p: version(p) for p in ["mesa", "deap", "pandas", "numpy", "networkx", "matplotlib"]}}

# 1. How many agent sweeps per call to model.step()
import agents
count = {"n": 0}
orig = agents.CongregantAgent.step
def counted(self):
    count["n"] += 1
    return orig(self)
agents.CongregantAgent.step = counted
random.seed(1); np.random.seed(1)
m = mod.EclesiaSimModel(seed=1)
sweeps = []
for i in range(5):
    before = count["n"]; m.step(); sweeps.append((count["n"] - before) / m.num_agents)
agents.CongregantAgent.step = orig
out["sweeps_per_step_call_(5_first_calls)"] = sweeps
out["model.steps_after_5_calls"] = m.steps
# The original version keeps a Mesa simulator in m.schedule. The corrected version has none, so the value is null.
simulator = getattr(m, "schedule", None)
out["simulator.time_after_5_calls"] = simulator.time if simulator is not None else None

# 2. Conservation and network degree
df, m = run(mod, 1)
tot = df[["NON_BELIEVER", "ENTHUSIAST", "DISCIPLE", "INACTIVE"]].sum(axis=1)
out["population_conservation"] = bool((tot == 1000).all())
out["series_rows"] = len(df)
degrees = [d for _, d in m.G.degree()]
out["default_network"] = {"degree_mean": float(np.mean(degrees)), "degree_min": min(degrees), "degree_max": max(degrees),
                      "fraction_degree<=3": float(np.mean(np.array(degrees) <= 3))}

# 3. Reproducibility
df2, _ = run(mod, 1)
out["same_global_and_model_seed_reproduces"] = bool(df.equals(df2))
random.seed(999); np.random.seed(999)
m3 = mod.EclesiaSimModel(seed=1); m3.datacollector.collect(m3)
for _ in range(119):
    m3.step(); m3.datacollector.collect(m3)
df3 = m3.datacollector.get_model_vars_dataframe()
out["model_seed_alone_reproduces"] = bool((df3["DISCIPLE"].values == df["DISCIPLE"].values).all())

# 4. Time
t = time.perf_counter()
for s in range(5):
    run(mod, 100 + s)
out["mean_time_per_simulation_s"] = (time.perf_counter() - t) / 5

json.dump(out, open(a.output, "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
