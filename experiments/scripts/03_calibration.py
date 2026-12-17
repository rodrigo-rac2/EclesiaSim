"""Experiment 3: calibration by genetic algorithm with the ga_calibration.py of the repository.

The module is imported without changes and its main_ga() function is called as it is.
What this script adds, outside the original code:
  1. seeds for the global generators (random and numpy), which the original does not fix.
  2. parallel evaluation (toolbox.map with multiprocessing), to fit in a few minutes.
  3. a fixed global seed before each evaluation, so that the networks of the 3 replicates
     are the same for every individual (the fitness becomes deterministic).
Targets:
  linear    = TARGET_SERIES of the repository, np.linspace(40, 600, 120). It is a synthetic target, not real data.
  synthetic = mean membership of 30 simulations with known parameters (the model defaults).
              It tests whether the GA recovers known parameters.
"""
import argparse, json, multiprocessing as mp, os, random, sys, time
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--code", required=True)
ap.add_argument("--output", required=True)
ap.add_argument("--target", choices=["linear", "synthetic"], required=True)
ap.add_argument("--base-summary", help="01_base_summary_by_step.csv (for the synthetic target)")
ap.add_argument("--ga-seeds", type=int, nargs="+", default=[1, 2, 3])
ap.add_argument("--processes", type=int, default=10)
a = ap.parse_args()
sys.path.insert(0, a.code)
import ga_calibration as cg  # noqa: E402
from common import import_model, run  # noqa: E402
mod = import_model(a.code)
os.makedirs(a.output, exist_ok=True)

TRUE_PARAMS = {"beta": 0.05, "tau": 12, "delta": 3, "initial_proportion": 0.05, "p_exit": 0.01}
if a.target == "synthetic":
    cg.TARGET_SERIES = pd.read_csv(a.base_summary)["MEMBERSHIP_mean"].values
EVALUATION_SEED = 42
_orig = cg.evaluate_fitness


def evaluate(ind):
    random.seed(EVALUATION_SEED)
    np.random.seed(EVALUATION_SEED)
    return _orig(ind)


def decode(ind):
    v = [float(np.clip(ind[i], *cg.BOUNDS[i])) for i in range(5)]
    return {"beta": v[0], "tau": max(1, int(round(v[1]))), "delta": max(1, int(round(v[2]))),
            "initial_proportion": v[3], "p_exit": v[4]}


if __name__ == "__main__":
    pool = mp.get_context("fork").Pool(a.processes)
    n_eval = {"n": 0}

    def pool_map(f, items):
        items = list(items)
        n_eval["n"] += len(items)
        return pool.map(f, items)

    cg.toolbox.register("evaluate", evaluate)
    cg.toolbox.register("map", pool_map)

    logs, best_rows = [], []
    for sga in a.ga_seeds:
        random.seed(sga); np.random.seed(sga)
        n_eval["n"] = 0
        t0 = time.perf_counter()
        best, log = cg.main_ga()
        dt = time.perf_counter() - t0
        for reg in log:
            logs.append({"target": a.target, "ga_seed": sga, "generation": reg["gen"], "rmse_min": reg["min"], "rmse_mean": reg["avg"]})
        d = decode(best)
        outside = sum(1 for i in range(5) if not (cg.BOUNDS[i][0] <= best[i] <= cg.BOUNDS[i][1]))
        best_rows.append({"target": a.target, "ga_seed": sga, "rmse_best": best.fitness.values[0], **d,
                          "raw_genes": json.dumps([float(x) for x in best]), "genes_out_of_bounds": outside,
                          "evaluations": n_eval["n"], "simulations": n_eval["n"] * cg.NUM_REPLICATES, "time_s": round(dt, 1)})
        print(best_rows[-1])
    pool.close()
    pd.DataFrame(logs).to_csv(os.path.join(a.output, f"03_ga_{a.target}_convergence.csv"), index=False)
    best_df = pd.DataFrame(best_rows)

    # Re-evaluation of the best individual of each run with 30 independent seeds (101 to 130)
    curves = []
    for i, row in best_df.iterrows():
        p = {k: row[k] for k in ["beta", "tau", "delta", "initial_proportion", "p_exit"]}
        p["tau"], p["delta"] = int(p["tau"]), int(p["delta"])
        series = np.array([run(mod, s, **p)[0]["MEMBERSHIP"].values for s in range(101, 131)])
        rm = [float(np.sqrt(np.mean((x - cg.TARGET_SERIES) ** 2))) for x in series]
        best_df.loc[i, "rmse_reevaluated_mean_30"] = np.mean(rm)
        best_df.loc[i, "rmse_reevaluated_sd_30"] = np.std(rm, ddof=1)
        for t in range(series.shape[1]):
            curves.append({"target": a.target, "ga_seed": row["ga_seed"], "t": t, "target_value": float(cg.TARGET_SERIES[t]),
                           "membership_mean": series[:, t].mean(), "membership_sd": series[:, t].std(ddof=1)})
    best_df.to_csv(os.path.join(a.output, f"03_ga_{a.target}_best.csv"), index=False)
    cur = pd.DataFrame(curves); cur.round(3).to_csv(os.path.join(a.output, f"03_ga_{a.target}_curves.csv"), index=False)
    print(best_df.drop(columns="raw_genes").to_string())

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lg = pd.DataFrame(logs)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.5))
    for sga, g in lg.groupby("ga_seed"):
        l, = a1.plot(g.generation, g.rmse_min, marker="o", ms=4, label=f"minimum, seed {sga}")
        a1.plot(g.generation, g.rmse_mean, ls="--", color=l.get_color(), alpha=0.6, label=f"mean, seed {sga}")
    a1.set_xlabel("Generation"); a1.set_ylabel("RMSE (agents)"); a1.set_title("Convergence of the genetic algorithm")
    a1.legend(fontsize=7, frameon=False); a1.grid(alpha=0.3)
    a2.plot(range(len(cg.TARGET_SERIES)), cg.TARGET_SERIES, "k-", lw=2,
            label="synthetic target (linear 40 to 600)" if a.target == "linear" else "synthetic target (mean of 30 simulations, default parameters)")
    for sga, g in cur.groupby("ga_seed"):
        l, = a2.plot(g.t, g.membership_mean, label=f"best individual, seed {int(sga)}")
        a2.fill_between(g.t, g.membership_mean - g.membership_sd, g.membership_mean + g.membership_sd, color=l.get_color(), alpha=0.15, lw=0)
    a2.set_xlabel("Simulation step"); a2.set_ylabel("Membership (enthusiasts + disciples)")
    a2.set_title("Best individual re-evaluated with 30 seeds"); a2.legend(fontsize=7, frameon=False); a2.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(a.output, f"03_ga_{a.target}.png"), dpi=160)
