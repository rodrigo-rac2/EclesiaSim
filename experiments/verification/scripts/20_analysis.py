"""Join the outputs of 10_run_variant.py and compute the comparisons between variants.

Usage: python 20_analysis.py --results ../results
Variants: O = original (commit 1d8fb91). P = single step. S = seed passed to the network.
          PS = both corrections. PSA = PS with the activation order shuffled at each step.
The simulator is not run. The script only reads the CSV and JSON files already stored.
"""
import argparse, json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser(); ap.add_argument("--results", required=True); a = ap.parse_args()
R = a.results
STATES = ["NON_BELIEVER", "ENTHUSIAST", "DISCIPLE", "INACTIVE"]
V = ["O", "P", "S", "PS", "PSA"]
base = {v: pd.read_csv(os.path.join(R, f"base_{v}.csv")) for v in V}
rep = {v: pd.read_csv(os.path.join(R, f"repeatability_{v}.csv")) for v in V}
fits = {v: pd.read_csv(os.path.join(R, f"fitness_{v}.csv")) for v in V}
var = {v: json.load(open(os.path.join(R, f"variant_{v}.json"))) for v in V}
rng = np.random.default_rng(12345)
B = 10000
res = {}


def ind(df, points=120):
    """Indicators by seed in the 120-point protocol (t from 0 to 119)."""
    rows = []
    for s, g in df[df.t < points].groupby("seed"):
        g = g.reset_index(drop=True)
        rows.append({"seed": s, "peak": g.MEMBERSHIP.max(), "t_peak": g.MEMBERSHIP.idxmax(), "final": g.MEMBERSHIP.iloc[-1],
                    "final_inactive": g.INACTIVE.iloc[-1], "final_non_believers": g.NON_BELIEVER.iloc[-1]})
    return pd.DataFrame(rows).set_index("seed")


def paired_ci(d):
    d = np.asarray(d, float)
    bs = rng.choice(d, size=(B, len(d)), replace=True).mean(axis=1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def independent_ci(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    bs = rng.choice(y, size=(B, len(y))).mean(axis=1) - rng.choice(x, size=(B, len(x))).mean(axis=1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


I = {v: ind(base[v]) for v in V}
INDS = ["peak", "t_peak", "final", "final_inactive", "final_non_believers"]

# A. Duplicated-step defect: O versus P (same random numbers, paired comparison)
piv = {v: {e: base[v].pivot(index="seed", columns="t", values=e).to_numpy() for e in STATES + ["MEMBERSHIP"]} for v in V}
equal = sum(all((piv["O"][e][i, 1:120] == piv["P"][e][i, 2:121]).all() for e in STATES) for i in range(30))
A = {"seeds_in_which_O[t]_==_P[t+1]_for_t_from_1_to_119_in_the_four_states": int(equal), "seeds": 30}
dif = piv["P"]["MEMBERSHIP"][:, :120] - piv["O"]["MEMBERSHIP"][:, :120]  # corrected minus original, same t
A["rmse_between_active_member_series_by_seed"] = {"mean": float(np.sqrt((dif ** 2).mean(axis=1)).mean()),
                                                           "sd": float(np.sqrt((dif ** 2).mean(axis=1)).std(ddof=1)),
                                                           "max": float(np.sqrt((dif ** 2).mean(axis=1)).max())}
md = dif.mean(axis=0)
A["mean_difference_by_step_(P-O)"] = {"minimum": float(md.min()), "t_of_minimum": int(md.argmin()), "maximum": float(md.max()),
                                        "t_of_maximum": int(md.argmax()), "mean_absolute_value": float(np.abs(dif).mean())}
A["indicators"] = {}
for k in INDS:
    d = I["P"][k] - I["O"][k]
    A["indicators"][k] = {"O_mean": float(I["O"][k].mean()), "O_sd": float(I["O"][k].std(ddof=1)),
                           "P_mean": float(I["P"][k].mean()), "P_sd": float(I["P"][k].std(ddof=1)),
                           "paired_diff_mean": float(d.mean()), "paired_diff_sd": float(d.std(ddof=1)), "ci95_bootstrap": paired_ci(d),
                           "seeds_with_difference": int((d != 0).sum())}
target = np.linspace(40, 600, 120)  # TARGET_SERIES of the repository
rO = np.sqrt(((piv["O"]["MEMBERSHIP"][:, :120] - target) ** 2).mean(axis=1)); rP = np.sqrt(((piv["P"]["MEMBERSHIP"][:, :120] - target) ** 2).mean(axis=1))
A["rmse_against_the_repository_linear_target"] = {"O_mean": float(rO.mean()), "P_mean": float(rP.mean()), "paired_diff_mean": float((rP - rO).mean()),
                                                 "paired_diff_sd": float((rP - rO).std(ddof=1)), "ci95_bootstrap": paired_ci(rP - rO)}
res["A_duplicated_step_O_versus_P"] = A

# B. Unseeded network: same model seed, 10 states of the global generator
Bq = {}
for v in V:
    r = rep[v]
    nh = r.groupby("model_seed").series_hash.nunique()
    q = {"model_seeds_with_the_10_series_identical": int((nh == 1).sum()), "distinct_series_out_of_300": int(r.series_hash.nunique())}
    for k in ["peak", "t_peak", "final"]:
        g = r.groupby("model_seed")[k]
        vd = float(g.var(ddof=1).mean()); vt = float(r[k].var(ddof=1))
        # the fraction uses sums of squares (within the seeds over the total), so that it stays between 0 and 1
        sqd = float(((r[k] - g.transform("mean")) ** 2).sum()); sqt = float(((r[k] - r[k].mean()) ** 2).sum())
        q[k] = {"sd_within_same_seed": float(np.sqrt(vd)), "sd_total_300": float(np.sqrt(vt)),
                "variance_fraction_within_same_seed": sqd / sqt if sqt else 0.0,
                "mean_range_within_seed": float((g.max() - g.min()).mean()), "maximum_range": float((g.max() - g.min()).max())}
    f = fits[v].fitness_rmse
    q["fitness_of_same_individual_30_evaluations"] = {"mean": float(f.mean()), "sd": float(f.std(ddof=1)), "min": float(f.min()), "max": float(f.max()),
                                                     "distinct_values": int(f.round(9).nunique())}
    Bq[v] = q
res["B_unseeded_network"] = Bq

# C and D. Comparison of indicators between variants with different random streams (independent samples)
def compare(x, y):
    o = {}
    for k in INDS:
        o[k] = {f"{x}_mean": float(I[x][k].mean()), f"{x}_sd": float(I[x][k].std(ddof=1)), f"{y}_mean": float(I[y][k].mean()),
                f"{y}_sd": float(I[y][k].std(ddof=1)), "diff_of_means": float(I[y][k].mean() - I[x][k].mean()),
                "ci95_bootstrap": independent_ci(I[x][k], I[y][k])}
    return o
res["C_original_versus_corrected_O_versus_PS"] = compare("O", "PS")
res["D_fixed_order_versus_random_order_PS_versus_PSA"] = compare("PS", "PSA")

# E. Tracing and tests
res["E_tracing"] = {v: {"enthusiasm_duration_of_converts": var[v]["trace_enthusiasm_duration_of_converts_(collections: agents)"],
                             "non_believer_to_inactive_transitions": var[v]["trace_non_believer_to_inactive_transitions_between_collections"],
                             "transitions_total": var[v]["trace_observed_transitions_total"]} for v in V}
tt = pd.DataFrame({v: {k: ("passed" if t["passed"] else "FAILED") for k, t in var[v]["tests"].items()} for v in V})
tt.loc["tests_passed"] = [f'{var[v]["tests_passed"]} of {var[v]["tests_total"]}' for v in V]
tt.to_csv(os.path.join(R, "tests_by_variant.csv"))
res["F_tests_passed"] = {v: f'{var[v]["tests_passed"]} of {var[v]["tests_total"]}' for v in V}
res["F_failing_tests"] = {v: [k for k, t in var[v]["tests"].items() if not t["passed"]] for v in V}

json.dump(res, open(os.path.join(R, "comparison_summary.json"), "w"), indent=2, ensure_ascii=False)
pd.concat({v: I[v] for v in V}, names=["variant"]).to_csv(os.path.join(R, "indicators_by_seed.csv"))
print(json.dumps(res, indent=2, ensure_ascii=False))

# Figure
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
t = np.arange(120)
a1.plot(t, md, color="k", lw=1.5, label="mean of 30 seeds")
sd = dif.std(axis=0, ddof=1)
a1.fill_between(t, md - sd, md + sd, color="k", alpha=0.15, lw=0, label="± 1 standard deviation")
a1.axhline(0, color="gray", lw=0.8)
a1.set_xlabel("Call to step()"); a1.set_ylabel("Difference in active members (agents)")
a1.set_title("(a) Variant P minus original, same seed"); a1.legend(fontsize=8, frameon=False); a1.grid(alpha=0.3)
r = rep["O"]
a2.scatter(r.model_seed, r.peak, s=9, color="#d95f02", alpha=0.7, label="original: 10 runs per seed")
rs = rep["S"].groupby("model_seed").peak.first()
a2.scatter(rs.index, rs.values, s=28, marker="_", color="k", label="variant S: 10 identical runs")
a2.set_xlabel("Model seed"); a2.set_ylabel("Peak of active members (agents)")
a2.set_title("(b) Same model seed, global generator varying"); a2.grid(alpha=0.3)
a2.set_ylim(120, 425); a2.legend(fontsize=8, frameon=True, loc="lower left", ncol=1)
fig.tight_layout(); fig.savefig(os.path.join(R, "figure_effect_of_defects.png"), dpi=160)
