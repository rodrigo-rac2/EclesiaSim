"""Run all the verification measurements on ONE variant of the EclesiaSim code.

Usage: python 10_run_variant.py --code <folder with agents.py, model.py, ga_calibration.py> --label O --output <folder>

Each variant runs in its own process, because the modules are always named `model` and `agents`.
Nothing here changes the code of the variant. The measurements are:
  1. agent sweeps per call to step() and the model.steps counter
  2. base run: seeds 1 to 30, 121 points, global generator fixed with the same seed (protocol of the earlier experiments)
  3. repeatability: model seed 1 to 30, each with 10 different states of the global generator (1001 to 1010)
  4. fitness noise: evaluate_fitness() of the repository, same individual, 30 states of the global generator (2001 to 2030)
  5. verification tests (invariants, degenerate tests and extreme-condition tests)
  6. tracing (traces): observed duration of the enthusiasm of the converts and transitions observed between collections
"""
import argparse, hashlib, json, os, random, sys, time
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--code", required=True)
ap.add_argument("--label", required=True)
ap.add_argument("--output", required=True)
a = ap.parse_args()
sys.path.insert(0, a.code)
import agents  # noqa: E402
import model as mod  # noqa: E402

os.makedirs(a.output, exist_ok=True)
STATES = ["NON_BELIEVER", "ENTHUSIAST", "DISCIPLE", "INACTIVE"]
SEEDS = range(1, 31)
t_start = time.perf_counter()


def run(model_seed, global_seed, points=120, **params):
    """Initial collection and then (points - 1) calls to step() with a collection, as in ga_calibration.py."""
    if global_seed is not None:
        random.seed(global_seed)
        np.random.seed(global_seed)
    m = mod.EclesiaSimModel(seed=model_seed, **params)
    m.datacollector.collect(m)
    for _ in range(points - 1):
        m.step()
        m.datacollector.collect(m)
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    df["MEMBERSHIP"] = df["ENTHUSIAST"] + df["DISCIPLE"]
    return df, m


def run_with_trace(seed, points=120, **params):
    """Same as run(), but keeps the state of each agent at each collection."""
    random.seed(seed); np.random.seed(seed)
    m = mod.EclesiaSimModel(seed=seed, **params)
    trace = [[ag.state for ag in m.congregant_agents]]
    for _ in range(points - 1):
        m.step()
        trace.append([ag.state for ag in m.congregant_agents])
    return np.array(trace), m


def indicators(df):
    return {"peak": int(df.MEMBERSHIP.max()), "t_peak": int(df.MEMBERSHIP.idxmax()),
            "final": int(df.MEMBERSHIP.iloc[-1]), "final_inactive": int(df.INACTIVE.iloc[-1]),
            "final_non_believers": int(df.NON_BELIEVER.iloc[-1])}


out = {"label": a.label, "python": sys.version.split()[0]}

# 1. Sweeps per call to step()
count = {"n": 0}
orig = agents.CongregantAgent.step
def counted(self):
    count["n"] += 1
    return orig(self)
agents.CongregantAgent.step = counted
random.seed(1); np.random.seed(1)
m = mod.EclesiaSimModel(seed=1)
sweeps = []
for _ in range(5):
    before = count["n"]; m.step(); sweeps.append((count["n"] - before) / m.num_agents)
agents.CongregantAgent.step = orig
out["sweeps_first_5_calls"] = sweeps
out["model.steps_after_5_calls"] = int(m.steps)

# 2. Base run, 121 points (the extra point is used to check the one-step shift)
parts = []
for s in SEEDS:
    df, _ = run(s, s, points=121)
    df = df[STATES + ["MEMBERSHIP"]].copy(); df.insert(0, "t", range(len(df))); df.insert(0, "seed", s)
    parts.append(df)
pd.concat(parts, ignore_index=True).to_csv(os.path.join(a.output, f"base_{a.label}.csv"), index=False)

# 3. Repeatability with the model seed fixed and the global generator varying
rows = []
for s in SEEDS:
    for g in range(1001, 1011):
        df, _ = run(s, g)
        h = hashlib.sha256(df[STATES].to_numpy().tobytes()).hexdigest()[:16]
        rows.append({"model_seed": s, "global_state": g, "series_hash": h, **indicators(df)})
pd.DataFrame(rows).to_csv(os.path.join(a.output, f"repeatability_{a.label}.csv"), index=False)

# 4. Noise of the repository fitness for one individual (default parameters, linear target of the repository)
import ga_calibration as cg  # noqa: E402
fit = []
for g in range(2001, 2031):
    random.seed(g); np.random.seed(g)
    fit.append(float(cg.evaluate_fitness([0.05, 12, 3, 0.05, 0.01])[0]))
pd.DataFrame({"global_state": range(2001, 2031), "fitness_rmse": fit}).to_csv(
    os.path.join(a.output, f"fitness_{a.label}.csv"), index=False)

# 5. Verification tests
tests = {}
def record(name, passed, detail):
    tests[name] = {"passed": bool(passed), "detail": detail}

df, m = run(1, 1)
tot = df[STATES].sum(axis=1)
record("T1_population_conservation", (tot == m.num_agents).all(), f"minimum sum {int(tot.min())}, maximum {int(tot.max())}")
record("T2_one_sweep_per_step_call", all(v == 1.0 for v in sweeps), f"sweeps in the first 5 calls: {sweeps}")
record("T3_step_counter_equals_number_of_calls", out["model.steps_after_5_calls"] == 5,
          f"model.steps = {out['model.steps_after_5_calls']} after 5 calls")
d1, _ = run(1, 111); d2, _ = run(1, 222)
record("T4_model_seed_reproduces_the_run", d1[STATES].equals(d2[STATES]),
          f"differing points in the disciple series: {int((d1.DISCIPLE != d2.DISCIPLE).sum())} of {len(d1)}")
trace, _ = run_with_trace(1)
forbidden = {("INACTIVE", "NON_BELIEVER"), ("INACTIVE", "ENTHUSIAST"), ("INACTIVE", "DISCIPLE"), ("DISCIPLE", "ENTHUSIAST"),
         ("DISCIPLE", "NON_BELIEVER"), ("ENTHUSIAST", "NON_BELIEVER")}
obs = {}
for t in range(1, len(trace)):
    changed = trace[t] != trace[t - 1]
    for src, dst in zip(trace[t - 1][changed], trace[t][changed]):
        obs[(str(src), str(dst))] = obs.get((str(src), str(dst)), 0) + 1
record("T5_no_forbidden_transition", not (set(obs) & forbidden), {f"{k[0]}->{k[1]}": v for k, v in sorted(obs.items())})
df, _ = run(1, 1, beta=0.0)
record("T6_degenerate_beta_zero_no_conversion", df.NON_BELIEVER.nunique() == 1, f"non-believers: from {int(df.NON_BELIEVER.iloc[0])} to {int(df.NON_BELIEVER.iloc[-1])}")
df, _ = run(1, 1, p_exit=0.0)
record("T7_extreme_p_exit_zero_no_inactive", int(df.INACTIVE.max()) == 0, f"maximum inactive: {int(df.INACTIVE.max())}")
df, _ = run(1, 1, initial_proportion=0.0)
record("T8_extreme_no_initial_enthusiasts_nothing_changes", int(df.NON_BELIEVER.min()) == m.num_agents, f"minimum non-believers: {int(df.NON_BELIEVER.min())}")
TAU = 12
df, _ = run(1, 1, beta=0.0, p_exit=0.0, initial_proportion=0.2, tau=TAU)
first_zero = int((df.ENTHUSIAST == 0).idxmax())
record("T9_initial_enthusiasm_lasts_tau_calls", first_zero == TAU,
          f"tau = {TAU}. The initial enthusiasts become disciples at collection {first_zero}")
df, _ = run(1, 1, network_topology="star")
record("T10_star_network_runs_and_conserves", (df[STATES].sum(axis=1) == 1000).all(), "sum of states equal to 1000 in all collections")
out["tests"] = tests
out["tests_passed"] = sum(t["passed"] for t in tests.values())
out["tests_total"] = len(tests)

# 6. Tracing: observed duration of the enthusiasm of the converts, without exit (p_exit = 0), tau = 12
dur = {}
nb_inactive = 0
transitions_total = 0
for s in SEEDS:
    trace, _ = run_with_trace(s, p_exit=0.0)
    e = trace == "ENTHUSIAST"
    for j in range(trace.shape[1]):
        if trace[0, j] != "NON_BELIEVER" or trace[-1, j] != "DISCIPLE":
            continue  # only agents converted during the run that became disciples
        n = int(e[:, j].sum())
        dur[n] = dur.get(n, 0) + 1
    # with the default parameters: NON_BELIEVER -> INACTIVE transitions observed between two collections
    trace2, _ = run_with_trace(s)
    for t in range(1, len(trace2)):
        changed = trace2[t] != trace2[t - 1]
        transitions_total += int(changed.sum())
        nb_inactive += int(((trace2[t - 1] == "NON_BELIEVER") & (trace2[t] == "INACTIVE")).sum())
out["trace_enthusiasm_duration_of_converts_(collections: agents)"] = {str(k): v for k, v in sorted(dur.items())}
out["trace_non_believer_to_inactive_transitions_between_collections"] = nb_inactive
out["trace_observed_transitions_total"] = transitions_total

out["total_time_s"] = round(time.perf_counter() - t_start, 1)
json.dump(out, open(os.path.join(a.output, f"variant_{a.label}.json"), "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
