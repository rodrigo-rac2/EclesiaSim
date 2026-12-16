"""Repeatability from a single seed, with the quantities of Section 4.2 of the paper.

Usage: python repeatability.py --sim <adapter> --output <folder>
Conditions, with model seeds 1 to 30 and 10 runs per seed:
  A. model seed fixed and global generators (random and numpy) in different states;
  B. model seed fixed and global generators in the same state;
  C. (simulators without a seed argument) documented use, without the subclass, with the
     global generators in the same state.
For each condition: number of distinct series among the 300 runs (the seed is not part of the
comparison, as in series_hash.nunique() in the programs of the paper), range of the peak among the
10 runs of one seed (mean and maximum) and share of the variance of the peak within the seed
(sum of squares within the seeds divided by the total sum of squares, between 0 and 1).
At the end, number of distinct series among the 30 seeds, with the global generators put back
in the same state before each seed.
"""
import argparse
import importlib
import json
import os
import random
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adapters.base import stop_requested  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--sim", required=True)
ap.add_argument("--output", required=True)
a = ap.parse_args()
ad = importlib.import_module(f"adapters.{a.sim}")
SEEDS, RUNS = range(1, 31), 10


def condition(name, global_state, **kw):
    rows, series, series_by_seed = [], set(), {}
    for s in SEEDS:
        for r in range(RUNS):
            g = global_state(s, r)
            random.seed(g); np.random.seed(g)
            df = ad.simulate({}, s, **kw)
            x = df[ad.SERIES].values
            key = tuple(map(tuple, df.values.tolist()))  # all the collected series
            series.add(key)
            series_by_seed.setdefault(s, set()).add(key)
            rows.append({"sim": ad.NAME, "condition": name, "seed": s, "run": r, "global_state": g,
                           "peak": float(x.max()), "peak_step": int(x.argmax()), "final": float(x[-1])})
    d = pd.DataFrame(rows)
    by_seed = d.groupby("seed").peak
    amp = by_seed.max() - by_seed.min()
    sq_within = float(((d.peak - by_seed.transform("mean")) ** 2).sum())
    sq_total = float(((d.peak - d.peak.mean()) ** 2).sum())
    step = d.groupby("seed").peak_step
    amp_step = step.max() - step.min()
    summary = {"condition": name, "runs": len(d),
              "seeds_with_the_10_runs_identical": int(sum(len(v) == 1 for v in series_by_seed.values())),
              "distinct_series": len(series),
              "mean_range_of_peak_step": float(amp_step.mean()), "maximum_range_of_peak_step": float(amp_step.max()),
              "mean_range_of_peak": float(amp.mean()), "maximum_range_of_peak": float(amp.max()),
              "mean_peak": float(d.peak.mean()),
              "variance_share_within_seed": (sq_within / sq_total) if sq_total > 0 else None}
    return d, summary


if __name__ == "__main__":
    if stop_requested():
        sys.exit("STOP found")
    os.makedirs(a.output, exist_ok=True)
    frames, summaries = [], []
    d, r = condition("A: fixed seed, different globals", lambda s, r: 100000 + 1000 * s + r); frames.append(d); summaries.append(r)
    d, r = condition("B: fixed seed, same globals", lambda s, r: s); frames.append(d); summaries.append(r)
    if "with_seed" in ad.simulate.__code__.co_varnames:
        d, r = condition("C: no seed in the constructor, same globals", lambda s, r: s, with_seed=False); frames.append(d); summaries.append(r)
    # different seeds give different series: the global generators return to the same state before
    # each seed, so that only the model seed changes among the 30 runs
    seen = set()
    for s in SEEDS:
        random.seed(1); np.random.seed(1)
        seen.add(tuple(ad.simulate({}, s)[ad.SERIES]))
    distinct = len(seen)
    output = {"sim": ad.NAME, "series": ad.SERIES, "conditions": summaries, "distinct_series_across_30_seeds": distinct}
    pd.concat(frames).to_csv(os.path.join(a.output, f"repeatability_{ad.NAME}.csv"), index=False)
    json.dump(output, open(os.path.join(a.output, f"repeatability_{ad.NAME}.json"), "w"), indent=2)
    print(json.dumps(output, indent=2))
