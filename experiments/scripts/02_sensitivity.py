"""Experiment 2: one-at-a-time (OAT) sensitivity analysis.

Each parameter varies alone and the others stay at the default value of the constructor.
10 seeds per configuration. Indicators: peak, step of the peak and final values.
"""
import argparse, os, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from common import import_model, run

DEFAULT = {"beta": 0.05, "tau": 12, "delta": 3, "p_exit": 0.01, "initial_proportion": 0.05,
           "rewiring_probability": 0.1, "network_topology": "small-world"}
GRID = {
    "beta": [0.01, 0.025, 0.05, 0.10, 0.20],
    "tau": [3, 6, 12, 24, 48],
    "delta": [1, 2, 3, 4, 6],
    "p_exit": [0.0, 0.005, 0.01, 0.02, 0.05],
    "initial_proportion": [0.01, 0.05, 0.10, 0.25],
    "rewiring_probability": [0.0, 0.1, 0.5, 1.0],
    "network_topology": ["small-world", "star"],
}
ap = argparse.ArgumentParser()
ap.add_argument("--code", required=True)
ap.add_argument("--output", required=True)
ap.add_argument("--seeds", type=int, default=10)
a = ap.parse_args()
mod = import_model(a.code)
os.makedirs(a.output, exist_ok=True)

t0 = time.perf_counter()
rows = []
for par, values in GRID.items():
    for v in values:
        for s in range(1, a.seeds + 1):
            df, _ = run(mod, s, **{par: v})
            df = df.reset_index(drop=True)
            rows.append({"parameter": par, "value": v, "seed": s,
                 "peak_membership": int(df.MEMBERSHIP.max()), "t_peak": int(df.MEMBERSHIP.idxmax()),
                 "final_membership": int(df.MEMBERSHIP.iloc[-1]), "final_inactive": int(df.INACTIVE.iloc[-1]),
                 "final_non_believers": int(df.NON_BELIEVER.iloc[-1])})
raw = pd.DataFrame(rows)
raw.to_csv(os.path.join(a.output, "02_sensitivity_raw.csv"), index=False)
IND = ["peak_membership", "t_peak", "final_membership", "final_inactive", "final_non_believers"]
res = raw.groupby(["parameter", "value"], sort=False)[IND].agg(["mean", "std"])
res.columns = [f"{c}_{k}" for c, k in res.columns]
res = res.round(2).reset_index()
res.to_csv(os.path.join(a.output, "02_sensitivity_summary.csv"), index=False)
print(res.to_string())

names = {"beta": "beta (conversion per contact)", "tau": "tau (duration of enthusiasm)", "delta": "delta (isolation threshold)",
         "p_exit": "p_exit (exit per step)", "initial_proportion": "initial proportion of enthusiasts",
         "rewiring_probability": "rewiring p (Watts-Strogatz)"}
fig, axs = plt.subplots(2, 3, figsize=(12, 6.5))
for ax, par in zip(axs.ravel(), names):
    r = res[res.parameter == par]
    x = range(len(r))
    for col, color, label in [("peak_membership", "#d95f02", "Membership at the peak"), ("final_membership", "#1b9e77", "Final membership (t=119)"),
                              ("final_inactive", "#7570b3", "Final inactive"), ("final_non_believers", "#7f7f7f", "Final non-believers")]:
        ax.errorbar(x, r[col + "_mean"], yerr=r[col + "_std"], marker="o", ms=4, capsize=3, color=color, label=label, lw=1.3)
    ax.set_xticks(list(x)); ax.set_xticklabels([str(v) for v in r.value]); ax.set_xlabel(names[par]); ax.grid(alpha=0.3)
    ax.axvline(list(r.value).index(DEFAULT[par]), color="k", ls=":", lw=0.8)
axs[0, 0].set_ylabel("Agents"); axs[1, 0].set_ylabel("Agents"); axs[0, 0].legend(fontsize=7, frameon=False)
fig.suptitle(f"One-at-a-time sensitivity, {a.seeds} seeds per point (dotted line: default value)")
fig.tight_layout(); fig.savefig(os.path.join(a.output, "02_sensitivity.png"), dpi=160)
print(f"total time: {time.perf_counter() - t0:.1f} s")
