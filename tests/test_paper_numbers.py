"""Regression of the numbers cited in the paper.

The programs of experiments/ are run again, with the seeds they record, on the original
version of the code (tag `original-version`), which is the version of the experiments of the
paper. Each number of the paper is then recomputed from the new output files.

Tolerance. Every simulation is repeatable from its seeds and the library versions are pinned,
so the only difference allowed is the rounding of the paper: the recomputed value, rounded to
the decimal places printed in the paper, must be the printed value. Counts must be equal.
The raw simulation outputs, which are integers, must also be equal to the files stored in the
repository.

The tests marked `slow` take several minutes and stay out of the default run:

    python -m pytest -m slow
"""
import io
import json
import math
import os
import subprocess
import sys
import tarfile

import numpy as np
import pandas as pd
import pytest

from helpers import run_script

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(REPO, "experiments", "scripts")
VERIFICATION = os.path.join(REPO, "experiments", "verification")
STORED = os.path.join(REPO, "experiments", "results")
STORED_VERIFICATION = os.path.join(VERIFICATION, "results")
VARIANTS = ["O", "P", "S", "PS", "PSA"]
ORIGINAL_SOURCES = ["agentes.py", "modelo.py", "calibracao_ga.py"]


def rounds_to(obtained, paper, decimals):
    return abs(float(obtained) - paper) <= 0.5 * 10 ** -decimals + 1e-9


def original_tag():
    for tag in ("original-version", "versao-original"):
        found = subprocess.run(["git", "-C", REPO, "rev-parse", "--verify", "--quiet", tag + "^{commit}"],
                               capture_output=True, text=True)
        if found.returncode == 0:
            return tag
    pytest.skip("the tag original-version is not in this clone (fetch the tags to run this test)")


@pytest.fixture(scope="module")
def original_code(tmp_path_factory):
    """Original version of the model, taken from the tag and written with the English names."""
    tag = original_tag()
    root = tmp_path_factory.mktemp("original")
    archive = subprocess.run(["git", "-C", REPO, "archive", "--format=tar", tag, "eclesiasim"],
                             capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(root / "pt", filter="data")
    subprocess.run([sys.executable, os.path.join(REPO, "tools", "translate_model_source.py"),
                    str(root / "pt" / "eclesiasim"), str(root / "en" / "eclesiasim")],
                   check=True, capture_output=True)
    return root / "en"


@pytest.fixture(scope="module")
def results(original_code, tmp_path_factory):
    """Experiments of sections 4.3 and 4.4: reference run, sensitivity, recovery and noise floor."""
    out = tmp_path_factory.mktemp("results")
    code = original_code / "eclesiasim"
    summary = out / "01_base_summary_by_step.csv"
    run_script(os.path.join(SCRIPTS, "01_base.py"), "--code", code, "--output", out)
    run_script(os.path.join(SCRIPTS, "02_sensitivity.py"), "--code", code, "--output", out)
    run_script(os.path.join(SCRIPTS, "03_calibration.py"), "--code", code, "--output", out,
               "--target", "synthetic", "--base-summary", summary, "--processes", min(10, os.cpu_count() or 1))
    run_script(os.path.join(SCRIPTS, "04_noise_floor.py"), "--code", code, "--base-summary", summary,
               "--output", out / "04_noise_floor.json")
    return out


@pytest.fixture(scope="module")
def verification(original_code, tmp_path_factory):
    """Experiments of section 4.2: the five variants of the code and their comparison."""
    root = tmp_path_factory.mktemp("verification")
    out = root / "results"
    subprocess.run(["sh", os.path.join(VERIFICATION, "scripts", "00_build_variants.sh"),
                    str(original_code), str(root / "variants")], check=True, capture_output=True)
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
    running = [subprocess.Popen([sys.executable, "10_run_variant.py", "--code", str(root / "variants" / v / "eclesiasim"),
                                 "--label", v, "--output", str(out)],
                                cwd=os.path.join(VERIFICATION, "scripts"), env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True) for v in VARIANTS]
    for variant, process in zip(VARIANTS, running):
        _, err = process.communicate()
        assert process.returncode == 0, f"variant {variant} failed:\n{err[-3000:]}"
    run_script(os.path.join(VERIFICATION, "scripts", "20_analysis.py"), "--results", out)
    return out


# ---------- facts that need no simulation

def test_original_simulator_has_326_lines():
    tag = original_tag()
    lines = 0
    for name in ORIGINAL_SOURCES:
        text = subprocess.run(["git", "-C", REPO, "show", f"{tag}:eclesiasim/{name}"],
                              capture_output=True, text=True, check=True).stdout
        lines += len(text.splitlines())
    assert lines == 326


def test_the_two_corrections_change_five_lines():
    def removed_and_added(name):
        with open(os.path.join(VERIFICATION, "corrections", name), encoding="utf-8") as f:
            body = [line for line in f if not line.startswith(("---", "+++"))]
        return sum(line.startswith("-") for line in body), sum(line.startswith("+") for line in body)

    removed, added = removed_and_added("P_single_step.diff")
    # the last line of the file appears as removed and added only because it loses the line break
    assert removed - added == 4
    assert removed_and_added("S_seed_in_network.diff") == (1, 1)


# ---------- section 4.3: reference run and sensitivity

def test_verification_program_on_the_original_version_equals_the_stored_file(original_code, tmp_path):
    # 00_verification.py also runs on the corrected version. Its output for the original version must
    # stay the stored one. The machine, the library versions and the measured time are not compared.
    output = tmp_path / "00_verification.json"
    run_script(os.path.join(SCRIPTS, "00_verification.py"), "--code", original_code / "eclesiasim", "--output", output)
    with open(output) as f:
        new = json.load(f)
    with open(os.path.join(STORED, "00_verification.json")) as f:
        stored = json.load(f)
    not_compared = {"python", "platform", "processor", "versions", "mean_time_per_simulation_s"}
    assert list(new) == list(stored)
    for key in stored:
        if key not in not_compared:
            assert new[key] == stored[key], key
    assert new["simulator.time_after_5_calls"] == 1


@pytest.mark.slow
def test_raw_outputs_of_the_reference_run_and_of_the_sensitivity_equal_the_stored_files(results):
    for name in ("01_base_raw.csv", "02_sensitivity_raw.csv"):
        new, stored = pd.read_csv(results / name), pd.read_csv(os.path.join(STORED, name))
        assert new.equals(stored), name


BASE_NUMBERS = [
    ("seeds", lambda b, g: g.ngroups, 30, 0),
    ("points per series", lambda b, g: len(b) / g.ngroups, 120, 0),
    ("initial active members", lambda b, g: b[b.t == 0].MEMBERSHIP.mean(), 50.4, 1),
    ("mean peak", lambda b, g: g.MEMBERSHIP.max().mean(), 311.8, 1),
    ("sd of the peak", lambda b, g: g.MEMBERSHIP.max().std(ddof=1), 36.8, 1),
    ("mean step of the peak", lambda b, g: g.MEMBERSHIP.apply(lambda s: s.to_numpy().argmax()).mean(), 38, 0),
    ("mean at step 119", lambda b, g: b[b.t == 119].MEMBERSHIP.mean(), 159.0, 1),
    ("sd at step 119", lambda b, g: b[b.t == 119].MEMBERSHIP.std(ddof=1), 21.7, 1),
]


@pytest.mark.slow
@pytest.mark.parametrize("name, compute, paper, decimals", BASE_NUMBERS, ids=[n[0] for n in BASE_NUMBERS])
def test_reference_run_number(results, name, compute, paper, decimals):
    base = pd.read_csv(results / "01_base_raw.csv")
    obtained = compute(base, base.groupby("seed"))
    assert rounds_to(obtained, paper, decimals), f"{name}: obtained {obtained}, paper {paper}"


SENSITIVITY_NUMBERS = [
    ("peak with beta 0.05", "beta", 0.05, "peak_membership", 310.5),
    ("peak with beta 0.10", "beta", 0.10, "peak_membership", 697.0),
    ("peak with tau 24", "tau", 24, "peak_membership", 573.5),
    ("final level without exit", "p_exit", 0.0, "final_membership", 554.6),
    ("final level with p_exit 0.05", "p_exit", 0.05, "final_membership", 1.0),
]


@pytest.mark.slow
@pytest.mark.parametrize("name, parameter, value, column, paper", SENSITIVITY_NUMBERS,
                         ids=[n[0] for n in SENSITIVITY_NUMBERS])
def test_sensitivity_number(results, name, parameter, value, column, paper):
    raw = pd.read_csv(results / "02_sensitivity_raw.csv")
    rows = raw[(raw.parameter == parameter) & (raw.value.astype(str).map(lambda v: _same_number(v, value)))]
    assert len(rows) == 10
    assert rounds_to(rows[column].mean(), paper, 1), f"{name}: obtained {rows[column].mean()}, paper {paper}"


def _same_number(text, value):
    try:
        return float(text) == float(value)
    except ValueError:
        return False


@pytest.mark.slow
def test_sensitivity_has_300_simulations_with_10_seeds_per_value(results):
    raw = pd.read_csv(results / "02_sensitivity_raw.csv")
    sizes = raw.groupby(["parameter", "value"]).size()
    assert len(raw) == 300
    assert (sizes == 10).all()


# ---------- section 4.4: recovery of known parameters

TABLE_2 = [  # beta, tau, delta, initial proportion, p_exit, fitness, RMSE with 30 seeds, its sd
    (0.033, 53, 2, 0.091, 0.025, 22.1, 30.6, 9.0),
    (0.036, 30, 1, 0.070, 0.021, 21.0, 29.9, 11.4),
    (0.029, 54, 5, 0.110, 0.011, 23.0, 27.9, 7.5),
]
TABLE_2_COLUMNS = [("beta", 3), ("tau", 0), ("delta", 0), ("initial_proportion", 3), ("p_exit", 3),
                   ("rmse_best", 1), ("rmse_reevaluated_mean_30", 1), ("rmse_reevaluated_sd_30", 1)]


@pytest.mark.slow
@pytest.mark.parametrize("ga_run", [0, 1, 2], ids=["run 1", "run 2", "run 3"])
def test_table_2_row_of_each_ga_run(results, ga_run):
    best = pd.read_csv(results / "03_ga_synthetic_best.csv")
    assert best.ga_seed.tolist() == [1, 2, 3]
    wrong = [(column, best.loc[ga_run, column], paper) for (column, decimals), paper in zip(TABLE_2_COLUMNS, TABLE_2[ga_run])
             if not rounds_to(best.loc[ga_run, column], paper, decimals)]
    assert not wrong, wrong


@pytest.mark.slow
def test_table_2_row_of_the_target_parameters_and_the_noise_floor(results):
    with open(results / "04_noise_floor.json") as f:
        floor = json.load(f)
    best = pd.read_csv(results / "03_ga_synthetic_best.csv")
    mean, sd = floor["rmse_true_parameters_mean_30"], floor["rmse_true_parameters_sd_30"]
    assert rounds_to(floor["ga_fitness_true_parameters"], 47.3, 1)
    assert rounds_to(mean, 33.8, 1)
    assert rounds_to(sd, 17.9, 1)
    assert rounds_to(sd / math.sqrt(3), 10.3, 1)
    differences = sorted(mean - best.rmse_reevaluated_mean_30)
    assert rounds_to(differences[0], 3.2, 1) and rounds_to(differences[-1], 5.9, 1), differences


@pytest.mark.slow
def test_convergence_of_the_three_ga_runs(results):
    log = pd.read_csv(results / "03_ga_synthetic_convergence.csv")
    assert log.ga_seed.nunique() == 3
    assert log.generation.max() == 10
    first, last = log[log.generation == 0].rmse_min, log[log.generation == 10].rmse_min
    assert rounds_to(first.min(), 60.7, 1) and rounds_to(first.max(), 69.3, 1), first.tolist()
    assert rounds_to(last.min(), 21.0, 1) and rounds_to(last.max(), 23.0, 1), last.tolist()


@pytest.mark.slow
def test_ga_outputs_equal_the_stored_files(results):
    # The fitness values are floating-point numbers computed in other processes: equal up to 1e-9.
    new = pd.read_csv(results / "03_ga_synthetic_convergence.csv")
    stored = pd.read_csv(os.path.join(STORED, "03_ga_synthetic_convergence.csv"))
    assert new[["ga_seed", "generation"]].equals(stored[["ga_seed", "generation"]])
    assert np.allclose(new[["rmse_min", "rmse_mean"]], stored[["rmse_min", "rmse_mean"]], rtol=1e-9, atol=0)
    new_best = pd.read_csv(results / "03_ga_synthetic_best.csv")
    stored_best = pd.read_csv(os.path.join(STORED, "03_ga_synthetic_best.csv"))
    for column in ("tau", "delta", "genes_out_of_bounds", "evaluations", "simulations"):
        assert new_best[column].tolist() == stored_best[column].tolist(), column
    for column in ("rmse_best", "beta", "initial_proportion", "p_exit", "rmse_reevaluated_mean_30", "rmse_reevaluated_sd_30"):
        assert np.allclose(new_best[column], stored_best[column], rtol=1e-9, atol=0), column


# ---------- section 4.2: verification tests and the two defects

TABLE_1_FAILURES = {"O": {2, 3, 4, 9}, "P": {4}, "S": {2, 3, 9}, "PS": set()}


@pytest.mark.slow
@pytest.mark.parametrize("variant", list(TABLE_1_FAILURES))
def test_table_1_column_of_each_variant(verification, variant):
    with open(verification / f"variant_{variant}.json") as f:
        tests = json.load(f)["tests"]
    assert len(tests) == 10
    failed = {int(name.split("_")[0][1:]) for name, result in tests.items() if not result["passed"]}
    assert failed == TABLE_1_FAILURES[variant]


@pytest.mark.slow
def test_raw_outputs_of_the_variants_equal_the_stored_files(verification):
    for variant in VARIANTS:
        for name in (f"base_{variant}.csv", f"repeatability_{variant}.csv"):
            new, stored = pd.read_csv(verification / name), pd.read_csv(os.path.join(STORED_VERIFICATION, name))
            assert new.equals(stored), name


def _peaks(base):
    base = base[base.t <= 119]
    g = base.groupby("seed").MEMBERSHIP
    return g.max(), g.apply(lambda s: s.to_numpy().argmax())


@pytest.mark.slow
def test_duplicated_step_shifts_the_series_by_one_step(verification):
    states = ["NON_BELIEVER", "ENTHUSIAST", "DISCIPLE", "INACTIVE"]
    o, p = pd.read_csv(verification / "base_O.csv"), pd.read_csv(verification / "base_P.csv")
    equal = 0
    for seed in range(1, 31):
        a = o[(o.seed == seed) & (o.t >= 1) & (o.t <= 119)].sort_values("t")[states].to_numpy()
        b = p[(p.seed == seed) & (p.t >= 2) & (p.t <= 120)].sort_values("t")[states].to_numpy()
        equal += int(a.shape == (119, 4) and (a == b).all())
    assert equal == 30
    peak_o, step_o = _peaks(o)
    peak_p, step_p = _peaks(p)
    assert (peak_o == peak_p).all()
    assert ((step_p - step_o) == 1).all()
    difference = p[p.t <= 119].groupby("t").MEMBERSHIP.mean() - o[o.t <= 119].groupby("t").MEMBERSHIP.mean()
    assert rounds_to(difference.min(), -13.3, 1)
    assert difference.idxmin() == 6


@pytest.mark.slow
def test_unseeded_network_numbers_of_the_original_version(verification):
    runs = pd.read_csv(verification / "repeatability_O.csv")
    assert runs.groupby("model_seed").size().tolist() == [10] * 30
    assert runs.series_hash.nunique() == 300
    spread = runs.groupby("model_seed").peak.agg(lambda x: x.max() - x.min())
    assert rounds_to(spread.mean(), 99.9, 1)
    assert spread.max() == 180
    # share of the variance: sum of squares within the seeds over the total sum of squares
    within = ((runs.peak - runs.groupby("model_seed").peak.transform("mean")) ** 2).sum()
    total = ((runs.peak - runs.peak.mean()) ** 2).sum()
    assert rounds_to(100 * within / total, 44.9, 1)
    fitness = pd.read_csv(verification / "fitness_O.csv").fitness_rmse
    assert len(fitness) == 30 and fitness.nunique() == 30
    assert rounds_to(fitness.min(), 197.8, 1) and rounds_to(fitness.max(), 229.0, 1)


@pytest.mark.slow
def test_seeded_network_repeats_every_run_and_every_fitness_value(verification):
    runs = pd.read_csv(verification / "repeatability_S.csv")
    assert (runs.groupby("model_seed").series_hash.nunique() == 1).sum() == 30
    assert runs.series_hash.nunique() == 30
    fitness = pd.read_csv(verification / "fitness_S.csv").fitness_rmse
    assert len(fitness) == 30 and fitness.round(9).nunique() == 1


@pytest.mark.slow
def test_original_and_corrected_versions_compared_with_30_seeds(verification):
    with open(verification / "comparison_summary.json") as f:
        comparison = json.load(f)["C_original_versus_corrected_O_versus_PS"]
    peak_o, _ = _peaks(pd.read_csv(verification / "base_O.csv"))
    peak_ps, _ = _peaks(pd.read_csv(verification / "base_PS.csv"))
    assert rounds_to(peak_o.mean(), 311.8, 1)
    assert rounds_to(peak_ps.mean(), 301.6, 1)
    assert rounds_to(peak_ps.mean() - peak_o.mean(), -10.2, 1)
    low, high = comparison["peak"]["ci95_bootstrap"]
    assert rounds_to(low, -27.8, 1) and rounds_to(high, 8.6, 1), (low, high)
    assert len(comparison) == 5
    for indicator, values in comparison.items():
        assert values["ci95_bootstrap"][0] < 0 < values["ci95_bootstrap"][1], indicator
