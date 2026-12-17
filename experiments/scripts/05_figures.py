"""Redraw the four figures from the CSV files already stored in results/.

No simulation is run: the script reads the same data and changes only the labels
(titles, axes and legends), so that they use the terms of the final report.

Usage (from inside scripts/):  python 05_figures.py --results ../results
"""
import argparse, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--results", default="../results")
a = ap.parse_args()
R = a.results
SEEDS = r"$\mathit{seeds}$"
ACTIVE = "Active members (enthusiasts + disciples)"


def num(v):
    """Number without trailing zeros."""
    v = float(v)
    return str(int(v)) if v == int(v) else repr(v)


# ---------------------------------------------------------------- Figure 1
res = pd.read_csv(os.path.join(R, "01_base_summary_by_step.csv"), index_col="t")
n_seeds = pd.read_csv(os.path.join(R, "01_base_indicators_by_seed.csv")).shape[0]
colors = {"NON_BELIEVER": "#7f7f7f", "ENTHUSIAST": "#d95f02", "DISCIPLE": "#1b9e77", "INACTIVE": "#7570b3", "MEMBERSHIP": "#000000"}
labels = {"NON_BELIEVER": "Non-believers", "ENTHUSIAST": "Enthusiasts", "DISCIPLE": "Disciples", "INACTIVE": "Inactive", "MEMBERSHIP": ACTIVE}
fig, ax = plt.subplots(figsize=(7.5, 4.5))
for e in colors:
    m, d = res[f"{e}_mean"], res[f"{e}_std"]
    ax.plot(res.index, m, color=colors[e], label=labels[e], lw=2 if e == "MEMBERSHIP" else 1.4, ls="--" if e == "MEMBERSHIP" else "-")
    ax.fill_between(res.index, m - d, m + d, color=colors[e], alpha=0.15, lw=0)
ax.set_xlabel("Simulation step"); ax.set_ylabel("Number of agents")
ax.set_title(f"Reference run: mean and standard deviation of {n_seeds} {SEEDS}")
ax.legend(fontsize=8, frameon=False); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(R, "01_base.png"), dpi=160); plt.close(fig)

# ---------------------------------------------------------------- Figure 2
DEFAULT = {"beta": 0.05, "tau": 12, "delta": 3, "p_exit": 0.01, "initial_proportion": 0.05, "rewiring_probability": 0.1}
names = {"beta": "beta (probability of conversion per contact)", "tau": "tau (duration of enthusiasm, in steps)",
         "delta": "delta (maximum connections for the second draw)", "p_exit": "p_exit (probability of exit per step)",
         "initial_proportion": "initial_proportion (probability of starting as an enthusiast)",
         "rewiring_probability": "rewiring_probability (rewiring probability of the network)"}
sens = pd.read_csv(os.path.join(R, "02_sensitivity_summary.csv"))
n_sens = pd.read_csv(os.path.join(R, "02_sensitivity_raw.csv")).seed.nunique()
fig, axs = plt.subplots(2, 3, figsize=(12.5, 6.8))
for ax, par in zip(axs.ravel(), names):
    r = sens[sens.parameter == par]
    val = [float(v) for v in r.value]
    x = range(len(r))
    for col, color, leg in [("peak_membership", "#d95f02", "Active members at the peak"), ("final_membership", "#1b9e77", "Active members at step 119"),
                          ("final_inactive", "#7570b3", "Inactive at step 119"), ("final_non_believers", "#7f7f7f", "Non-believers at step 119")]:
        ax.errorbar(x, r[col + "_mean"], yerr=r[col + "_std"], marker="o", ms=4, capsize=3, color=color, label=leg, lw=1.3)
    ax.set_xticks(list(x)); ax.set_xticklabels([num(v) for v in val]); ax.set_xlabel(names[par], fontsize=9); ax.grid(alpha=0.3)
    ax.axvline(val.index(float(DEFAULT[par])), color="k", ls=":", lw=0.8)
axs[0, 0].set_ylabel("Number of agents"); axs[1, 0].set_ylabel("Number of agents"); axs[0, 0].legend(fontsize=7, frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.6))
fig.suptitle(f"One-at-a-time sensitivity analysis: {n_sens} {SEEDS} per value (dotted line: default value)")
fig.tight_layout(); fig.savefig(os.path.join(R, "02_sensitivity.png"), dpi=160); plt.close(fig)

# ---------------------------------------------------------------- Figures 3 and 4
TARGET_LABELS = {"linear": "target series of the repository (straight line from 40 to 600)",
                 "synthetic": "synthetic target (mean of the 30 runs with the default parameters)"}
for target in TARGET_LABELS:
    lg = pd.read_csv(os.path.join(R, f"03_ga_{target}_convergence.csv"))
    cur = pd.read_csv(os.path.join(R, f"03_ga_{target}_curves.csv"))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.5))
    for sga, g in lg.groupby("ga_seed"):
        l, = a1.plot(g.generation, g.rmse_min, marker="o", ms=4, label=f"minimum RMSE, run {sga}")
        a1.plot(g.generation, g.rmse_mean, ls="--", color=l.get_color(), alpha=0.6, label=f"mean RMSE, run {sga}")
    a1.set_xlabel("Generation"); a1.set_ylabel("RMSE (number of agents)"); a1.set_title("Convergence of the genetic algorithm")
    a1.legend(fontsize=7, frameon=False); a1.grid(alpha=0.3)
    first = cur[cur.ga_seed == cur.ga_seed.iloc[0]]
    a2.plot(first.t, first.target_value, "k-", lw=2, label=TARGET_LABELS[target])
    for sga, g in cur.groupby("ga_seed"):
        l, = a2.plot(g.t, g.membership_mean, label=f"best individual, run {int(sga)}")
        a2.fill_between(g.t, g.membership_mean - g.membership_sd, g.membership_mean + g.membership_sd, color=l.get_color(), alpha=0.15, lw=0)
    a2.set_xlabel("Simulation step"); a2.set_ylabel(ACTIVE)
    a2.set_title(f"Best individual run with 30 new {SEEDS}"); a2.legend(fontsize=7, frameon=False); a2.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(R, f"03_ga_{target}.png"), dpi=160); plt.close(fig)
print("figures written to", R)
