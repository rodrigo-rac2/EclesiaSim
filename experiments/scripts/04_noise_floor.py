"""Noise floor of the parameter recovery: RMSE of simulations made with the true
(default) parameters against the synthetic target (mean of the 30 seeds of experiment 1).
It uses seeds 101 to 130, the same as the re-evaluation of the best individuals of the GA,
and also the exact GA fitness (3 replicates, global seed 42) for the true parameters."""
import argparse, json, random, sys
import numpy as np, pandas as pd
ap = argparse.ArgumentParser(); ap.add_argument("--code", required=True); ap.add_argument("--base-summary", required=True); ap.add_argument("--output", required=True)
a = ap.parse_args()
sys.path.insert(0, a.code)
import ga_calibration as cg
from common import import_model, run
mod = import_model(a.code)
target = pd.read_csv(a.base_summary)["MEMBERSHIP_mean"].values
rm = [float(np.sqrt(np.mean((run(mod, s)[0]["MEMBERSHIP"].values - target) ** 2))) for s in range(101, 131)]
cg.TARGET_SERIES = target
random.seed(42); np.random.seed(42)
fit = cg.evaluate_fitness([0.05, 12, 3, 0.05, 0.01])[0]
out = {"rmse_true_parameters_mean_30": float(np.mean(rm)), "rmse_true_parameters_sd_30": float(np.std(rm, ddof=1)),
       "ga_fitness_true_parameters": float(fit)}
json.dump(out, open(a.output, "w"), indent=2); print(out)
