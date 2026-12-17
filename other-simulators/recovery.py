"""Recovery of known parameters, with the procedure of the paper (Sections 3.2 and 4.4).

Usage: python recovery.py --sim <adapter> --output <folder> [--processes 4]
Steps: target (mean of 30 simulations, seeds 1 to 30, true parameters), three runs
of the genetic algorithm (seeds 1, 2 and 3), re-evaluation with 30 new seeds (101 to 130).
"""
import argparse
import importlib
import json
import multiprocessing as mp
import os
import random
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adapters.base import stop_requested  # noqa: E402
from common import ga_common as gc  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--sim", required=True)
ap.add_argument("--output", required=True)
ap.add_argument("--processes", type=int, default=4)
ap.add_argument("--ga-seeds", type=int, nargs="+", default=[1, 2, 3])
a = ap.parse_args()
ad = importlib.import_module(f"adapters.{a.sim}")
TRUE = {n: v for n, v, *_ in ad.PARAMS}
NAMES = list(TRUE)


def series(args):
    params, s = args
    return gc.run(ad, params, s)[ad.SERIES].values.astype(float)


CAL = None


def evaluate_global(ind):
    return CAL.evaluate(ind)


def rmse(x, target):
    return float(np.sqrt(np.mean((x - target) ** 2)))


if __name__ == "__main__":
    if stop_requested():
        sys.exit("STOP found")
    os.makedirs(a.output, exist_ok=True)
    pool0 = mp.get_context("fork").Pool(a.processes)
    target = np.mean(pool0.map(series, [(TRUE, s) for s in range(1, 31)]), axis=0)
    cal = gc.Calibration(ad, target)
    CAL = cal
    cal.toolbox.register("evaluate", evaluate_global)
    ind_true = [TRUE[n] for n in NAMES]
    fit_true = cal.evaluate(ind_true)[0]
    # fitness of the same solution, 30 times: with the global generators fixed (procedure) and without fixing
    rep_fix = [cal.evaluate(ind_true)[0] for _ in range(30)]
    rep_free = []
    for i in range(30):
        random.seed(1000 + i); np.random.seed(1000 + i)
        rep_free.append(cal.evaluate_without_fixing(ind_true)[0])
    rm_true = [rmse(x, target) for x in pool0.map(series, [(TRUE, s) for s in range(101, 131)])]
    pool0.close()

    pool = mp.get_context("fork").Pool(a.processes)  # created after the target, which the processes inherit
    n_eval = {"n": 0}

    def pool_map(f, items):
        items = list(items)
        n_eval["n"] += len(items)
        return pool.map(f, items)

    cal.toolbox.register("map", pool_map)
    logs, best_rows = [], []
    for sga in a.ga_seeds:
        if stop_requested():
            sys.exit("STOP found")
        random.seed(sga); np.random.seed(sga)
        n_eval["n"] = 0
        t0 = time.perf_counter()
        best, log = cal.main_ga()
        dt = time.perf_counter() - t0
        for reg in log:
            logs.append({"sim": ad.NAME, "ga_seed": sga, "generation": reg["gen"], "rmse_min": reg["min"], "rmse_mean": reg["avg"]})
        d = gc.decode(best, ad)
        outside = sum(1 for i, (_n, _v, lo, hi, _i) in enumerate(ad.PARAMS) if not (lo <= best[i] <= hi))
        rm = [rmse(x, target) for x in pool.map(series, [(d, s) for s in range(101, 131)])]
        row = {"sim": ad.NAME, "ga_seed": sga, "fitness": best.fitness.values[0], **d,
                 "genes_out_of_bounds": outside, "evaluations": n_eval["n"], "time_s": round(dt, 1),
                 "rmse_30_mean": float(np.mean(rm)), "rmse_30_sd": float(np.std(rm, ddof=1))}
        for n in NAMES:
            v = TRUE[n]
            row[f"recovered_{n}"] = bool(abs(d[n] - v) <= 0.2 * abs(v)) if v != 0 else bool(d[n] == 0)
        row["recovered"] = sum(row[f"recovered_{n}"] for n in NAMES)
        best_rows.append(row)
        print(json.dumps(row), flush=True)
    pool.close()

    pd.DataFrame(logs).to_csv(os.path.join(a.output, f"recovery_{ad.NAME}_convergence.csv"), index=False)
    best_df = pd.DataFrame(best_rows)
    best_df.to_csv(os.path.join(a.output, f"recovery_{ad.NAME}_best.csv"), index=False)
    pd.DataFrame({"t": range(len(target)), "target": target}).to_csv(os.path.join(a.output, f"recovery_{ad.NAME}_target.csv"), index=False)
    lg = pd.DataFrame(logs)
    sd_true = float(np.std(rm_true, ddof=1))
    summary = {
        "sim": ad.NAME, "series": ad.SERIES, "points": int(len(target)), "true_parameters": TRUE,
        "bounds": {n: [lo, hi] for n, _v, lo, hi, _i in ad.PARAMS},
        "fitness_true_parameters": float(fit_true),
        "fitness_true_30x_globals_fixed_distinct_values": len(set(rep_fix)),
        "fitness_true_30x_globals_fixed_min_max": [float(min(rep_fix)), float(max(rep_fix))],
        "fitness_true_30x_globals_free_distinct_values": len(set(rep_free)),
        "fitness_true_30x_globals_free_min_max": [float(min(rep_free)), float(max(rep_free))],
        "rmse_30_true_mean": float(np.mean(rm_true)), "rmse_30_true_sd": sd_true,
        "standard_error_of_mean_of_3": sd_true / 3 ** 0.5,
        "min_fitness_generation_0": [float(x) for x in lg[lg.generation == 0].rmse_min],
        "min_fitness_generation_10": [float(x) for x in lg[lg.generation == 10].rmse_min],
        "best_fitness_by_run": [float(x) for x in best_df.fitness],
        "rmse_30_solutions_mean": [float(x) for x in best_df.rmse_30_mean],
        "rmse_difference_true_minus_solutions": [float(np.mean(rm_true) - x) for x in best_df.rmse_30_mean],
        "parameters_recovered_by_run": [int(x) for x in best_df.recovered],
        "total_parameters": len(NAMES),
        "recovered_all_in_the_three_runs": bool((best_df.recovered == len(NAMES)).all()),
    }
    json.dump(summary, open(os.path.join(a.output, f"recovery_{ad.NAME}_summary.json"), "w"), indent=2)
    print(json.dumps(summary, indent=2))
