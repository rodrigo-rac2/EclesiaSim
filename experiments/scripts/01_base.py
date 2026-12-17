"""Experiment 1: base run with the default parameters of EclesiaSimModel, 30 seeds."""
import argparse, os, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from common import import_model, run

STATES = ["NON_BELIEVER", "ENTHUSIAST", "DISCIPLE", "INACTIVE", "MEMBERSHIP"]
ap = argparse.ArgumentParser()
ap.add_argument("--code", required=True)
ap.add_argument("--output", required=True)
ap.add_argument("--seeds", type=int, default=30)
a = ap.parse_args()
mod = import_model(a.code)
os.makedirs(a.output, exist_ok=True)

t0 = time.perf_counter()
parts = []
for s in range(1, a.seeds + 1):
    df, _ = run(mod, s)
    df = df[STATES].reset_index(drop=True)
    df.insert(0, "t", range(len(df)))
    df.insert(0, "seed", s)
    parts.append(df)
raw = pd.concat(parts, ignore_index=True)
raw.to_csv(os.path.join(a.output, "01_base_raw.csv"), index=False)

res = raw.groupby("t")[STATES].agg(["mean", "std", "min", "max"])
res.columns = [f"{c}_{k}" for c, k in res.columns]
res.round(3).to_csv(os.path.join(a.output, "01_base_summary_by_step.csv"))

# indicators by seed
ind = []
for s, g in raw.groupby("seed"):
    g = g.reset_index(drop=True)
    ind.append({"seed": s, "initial_membership": int(g.MEMBERSHIP.iloc[0]), "peak_membership": int(g.MEMBERSHIP.max()),
                "t_peak": int(g.MEMBERSHIP.idxmax()), "final_membership": int(g.MEMBERSHIP.iloc[-1]),
                "final_enthusiasts": int(g.ENTHUSIAST.iloc[-1]), "final_disciples": int(g.DISCIPLE.iloc[-1]),
                "final_inactive": int(g.INACTIVE.iloc[-1]), "final_non_believers": int(g.NON_BELIEVER.iloc[-1])})
ind = pd.DataFrame(ind)
ind.to_csv(os.path.join(a.output, "01_base_indicators_by_seed.csv"), index=False)
desc = ind.drop(columns="seed").agg(["mean", "std", "min", "max"]).T.round(2)
desc.to_csv(os.path.join(a.output, "01_base_indicators_summary.csv"))
print(desc)

fig, ax = plt.subplots(figsize=(7.5, 4.5))
colors = {"NON_BELIEVER": "#7f7f7f", "ENTHUSIAST": "#d95f02", "DISCIPLE": "#1b9e77", "INACTIVE": "#7570b3", "MEMBERSHIP": "#000000"}
labels = {"NON_BELIEVER": "Non-believers", "ENTHUSIAST": "Enthusiasts", "DISCIPLE": "Disciples", "INACTIVE": "Inactive",
          "MEMBERSHIP": "Membership (enthusiasts + disciples)"}
for e in STATES:
    m, d = res[f"{e}_mean"], res[f"{e}_std"]
    ax.plot(res.index, m, color=colors[e], label=labels[e], lw=2 if e == "MEMBERSHIP" else 1.4, ls="--" if e == "MEMBERSHIP" else "-")
    ax.fill_between(res.index, m - d, m + d, color=colors[e], alpha=0.15, lw=0)
ax.set_xlabel("Simulation step"); ax.set_ylabel("Number of agents")
ax.set_title(f"EclesiaSim, default parameters: mean and standard deviation of {a.seeds} seeds")
ax.legend(fontsize=8, frameon=False); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(a.output, "01_base.png"), dpi=160)
print(f"total time: {time.perf_counter() - t0:.1f} s")
