"""Recompute, from the raw files, every number cited in the CIbSE paper.
Usage: python 06_check_paper_numbers.py <results folder> <verification/results folder>"""
import sys, json, math
import numpy as np, pandas as pd
R, V = sys.argv[1], sys.argv[2]
ok = []; bad = []
def chk(name, obtained, paper, places=1):
    o = round(float(obtained), places)
    (ok if abs(o - paper) < 10**-places / 2 + 1e-9 else bad).append((name, o, paper))
    print(("OK    " if abs(o - paper) < 10**-places / 2 + 1e-9 else "ERROR ") + f"{name}: obtained {o} | paper {paper}")

# ---------- 4.3 reference run
b = pd.read_csv(f"{R}/01_base_raw.csv")
g = b.groupby("seed")
chk("seeds in the base run", g.ngroups, 30, 0)
chk("points per series", len(b) / g.ngroups, 120, 0)
ini = b[b.t == 0].MEMBERSHIP; end = b[b.t == 119].MEMBERSHIP
peak = g.MEMBERSHIP.max(); tp = g.apply(lambda d: d.t.values[d.MEMBERSHIP.values.argmax()])
chk("initial active members (mean)", ini.mean(), 50.4)
chk("mean peak", peak.mean(), 311.8); chk("peak sd", peak.std(ddof=1), 36.8)
chk("step of the peak (mean)", tp.mean(), 38, 0)
chk("mean final (t=119)", end.mean(), 159.0); chk("final sd", end.std(ddof=1), 21.7)
chk("sum of states = 1000 in every collection", (b[["NON_BELIEVER","ENTHUSIAST","DISCIPLE","INACTIVE"]].sum(axis=1) == 1000).all(), 1, 0)

# ---------- 4.3 sensitivity
s = pd.read_csv(f"{R}/02_sensitivity_raw.csv")
chk("sensitivity simulations", len(s), 300, 0)
chk("seeds per value (min)", s.groupby(["parameter","value"]).size().min(), 10, 0)
chk("seeds per value (max)", s.groupby(["parameter","value"]).size().max(), 10, 0)
m = s.groupby(["parameter","value"]).mean(numeric_only=True)
print("values tested:", {p: sorted(set(v for (pp, v) in m.index if pp == p)) for p in sorted(set(i[0] for i in m.index))})
def val(p, v, col):
    x = m.loc[p]; return x.loc[[i for i in x.index if float(i) == float(v)][0], col]
chk("peak with beta 0.05", val("beta", 0.05, "peak_membership"), 310.5)
chk("peak with beta 0.10", val("beta", 0.10, "peak_membership"), 697.0)
chk("peak with tau 24", val("tau", 24, "peak_membership"), 573.5)
chk("final without exit", val("p_exit", 0.0, "final_membership"), 554.6)
chk("final with p_exit 0.05", val("p_exit", 0.05, "final_membership"), 1.0)
chk("final with delta 3", val("delta", 3, "final_membership"), 153.0)
chk("final with delta 4", val("delta", 4, "final_membership"), 73.7)

# ---------- 4.4 calibration
for target, g0, gf in (("linear", (130.0, 179.8), (25.8, 51.7)), ("synthetic", (60.7, 69.3), (21.0, 23.0))):
    c = pd.read_csv(f"{R}/03_ga_{target}_convergence.csv")
    chk(f"{target}: runs", c.ga_seed.nunique(), 3, 0)
    chk(f"{target}: last generation", c.generation.max(), 10, 0)
    z = c[c.generation == 0].rmse_min; f = c[c.generation == c.generation.max()].rmse_min
    chk(f"{target}: gen 0 min", z.min(), g0[0]); chk(f"{target}: gen 0 max", z.max(), g0[1])
    mr = c.groupby("ga_seed").rmse_min.min() if target == "linear" else f  # linear: lowest of the whole run
    chk(f"{target}: lowest final min", mr.min(), gf[0]); chk(f"{target}: lowest final max", mr.max(), gf[1])
    # is the minimum of the last generation the lowest of the whole run?
    print("   lowest rmse_min of the whole run, by seed:", c.groupby("ga_seed").rmse_min.min().round(1).tolist(),
          "| in the last generation:", f.round(1).tolist())
best_df = pd.read_csv(f"{R}/03_ga_synthetic_best.csv")
tab = [(0.033, 53, 2, 0.091, 0.025, 22.1, 30.6, 9.0), (0.036, 30, 1, 0.070, 0.021, 21.0, 29.9, 11.4), (0.029, 54, 5, 0.110, 0.011, 23.0, 27.9, 7.5)]
for (i, r), t in zip(best_df.iterrows(), tab):
    n = f"Table 2, run {i+1}"
    chk(n + " beta", r.beta, t[0], 3); chk(n + " tau", r.tau, t[1], 0); chk(n + " delta", r.delta, t[2], 0)
    chk(n + " prop", r.initial_proportion, t[3], 3); chk(n + " p_exit", r.p_exit, t[4], 3)
    chk(n + " fitness", r.rmse_best, t[5]); chk(n + " RMSE 30", r.rmse_reevaluated_mean_30, t[6]); chk(n + " sd 30", r.rmse_reevaluated_sd_30, t[7])
p = json.load(open(f"{R}/04_noise_floor.json"))
chk("target: fitness", p["ga_fitness_true_parameters"], 47.3)
chk("target: RMSE 30", p["rmse_true_parameters_mean_30"], 33.8)
chk("target: sd 30", p["rmse_true_parameters_sd_30"], 17.9)
sd = p["rmse_true_parameters_sd_30"]; mu = p["rmse_true_parameters_mean_30"]
chk("standard error of the mean of 3 (sd/sqrt(3))", sd / math.sqrt(3), 10.3)
difs = sorted(mu - best_df.rmse_reevaluated_mean_30)
chk("smallest difference", difs[0], 3.2); chk("largest difference", difs[-1], 5.9)
print("   differences without rounding:", [round(d, 3) for d in difs], "| standard error without rounding:", round(sd / math.sqrt(3), 3))
print("   with the decimal places of the table: 33.8-30.6 =", round(33.8-30.6,1), "| 33.8-27.9 =", round(33.8-27.9,1), "| 17.9/sqrt(3) =", round(17.9/math.sqrt(3),2))
chk("mutation sigma / width of p_exit", 1.5 / 0.05, 30, 0)

# ---------- 4.2 variants
t = pd.read_csv(f"{V}/tests_by_variant.csv", index_col=0)
for v, n in (("O", 6), ("P", 9), ("S", 7), ("PS", 10)):
    chk(f"tests tests_passed {v}", (t[v] == "passed").sum(), n, 0)
chk("number of tests", sum(i.startswith("T") for i in t.index), 10, 0)
print(t[["O","P","S","PS"]].to_string())
O = pd.read_csv(f"{V}/base_O.csv"); P = pd.read_csv(f"{V}/base_P.csv"); PS = pd.read_csv(f"{V}/base_PS.csv")
est = ["NON_BELIEVER","ENTHUSIAST","DISCIPLE","INACTIVE"]
equal = 0
for sm in sorted(O.seed.unique()):
    o = O[O.seed == sm].sort_values("t"); q = P[P.seed == sm].sort_values("t")
    T = min(o.t.max(), q.t.max() - 1)
    a = o[(o.t >= 1) & (o.t <= T)][est].values; c = q[(q.t >= 2) & (q.t <= T + 1)][est].values
    equal += int((a == c).all())
chk("seeds in which O[t] = P[t+1], four states", equal, 30, 0)
def ind(D):
    D = D[D.t <= 119]; gg = D.groupby("seed")
    return gg.MEMBERSHIP.max(), gg.apply(lambda d: d.t.values[d.MEMBERSHIP.values.argmax()]), D[D.t == 119].set_index("seed").MEMBERSHIP
po, to, fo = ind(O); pp, tpp, fp = ind(P); pps, tps, fps = ind(PS)
chk("seeds with a different peak (O x P)", (po != pp).sum(), 0, 0)
chk("seeds with step of the peak +1 (O x P)", ((tpp - to) == 1).sum(), 30, 0)
d = (P[P.t<=119].groupby("t").MEMBERSHIP.mean() - O[O.t<=119].groupby("t").MEMBERSHIP.mean())
chk("largest mean difference by step (P-O)", d.min(), -13.3); chk("call of the largest difference", d.idxmin(), 6, 0)
chk("mean peak O", po.mean(), 311.8); chk("mean peak PS", pps.mean(), 301.6); chk("difference PS-O", pps.mean() - po.mean(), -10.2)
# independent percentile bootstrap (difference of means, independent samples), 10,000 resamples
rng = np.random.default_rng(12345); a = po.values; c = pps.values
bs = [c[rng.integers(0, 30, 30)].mean() - a[rng.integers(0, 30, 30)].mean() for _ in range(10000)]
lo, hi = np.percentile(bs, [2.5, 97.5]); print(f"   bootstrap 95% CI redone with another generator: [{lo:.1f}, {hi:.1f}] | paper [-27.8, 8.6]")
rc = json.load(open(f"{V}/comparison_summary.json"))
C = rc["C_original_versus_corrected_O_versus_PS"]
chk("CI lower bound (file)", C["peak"]["ci95_bootstrap"][0], -27.8); chk("CI upper bound (file)", C["peak"]["ci95_bootstrap"][1], 8.6)
chk("the other CIs include zero", all(C[k]["ci95_bootstrap"][0] < 0 < C[k]["ci95_bootstrap"][1] for k in C), 1, 0)
ro = pd.read_csv(f"{V}/repeatability_O.csv"); rs = pd.read_csv(f"{V}/repeatability_S.csv")
chk("distinct series in O", ro.series_hash.nunique(), 300, 0)
chk("runs per seed", ro.groupby("model_seed").size().min(), 10, 0)
amp = ro.groupby("model_seed").peak.agg(lambda x: x.max() - x.min())
chk("mean range of the peak", amp.mean(), 99.9); chk("maximum range", amp.max(), 180, 0)
# share of the variance: sum of squares within the seeds over the total sum of squares
within = ((ro.peak - ro.groupby("model_seed").peak.transform("mean")) ** 2).sum(); total = ((ro.peak - ro.peak.mean()) ** 2).sum()
chk("fraction of the variance within the seed (%)", 100 * within / total, 44.9)
print("   fraction without rounding:", round(within / total, 4))
chk("distinct series in S", rs.series_hash.nunique(), 30, 0)
chk("seeds of S with 10 identical runs", (rs.groupby("model_seed").series_hash.nunique() == 1).sum(), 30, 0)
ao = pd.read_csv(f"{V}/fitness_O.csv").fitness_rmse; as_ = pd.read_csv(f"{V}/fitness_S.csv").fitness_rmse
chk("fitness O: evaluations", len(ao), 30, 0); chk("fitness O: distinct values", ao.nunique(), 30, 0)
chk("fitness O: min", ao.min(), 197.8); chk("fitness O: max", ao.max(), 229.0)
chk("fitness S: distinct values", as_.round(9).nunique(), 1, 0)
print(f"\nTOTAL: {len(ok)} match, {len(bad)} diverge"); [print("  DIVERGES:", x) for x in bad]
