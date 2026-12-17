"""Integration tests of the experiment flow, with the code of this repository and fixed seeds.

The programs of experiments/scripts run as in the README, each in its own process:
a short reference run (two seeds instead of thirty), then the calibration target built
from it and the fitness of the true parameters against that target.
"""
import json
import os
import random

import numpy as np
import pandas as pd
import pytest

from helpers import STATES, run_script, run_series

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(REPO, "experiments", "scripts")
CODE = os.path.join(REPO, "eclesiasim")
BASE_FILES = ["01_base_raw.csv", "01_base_summary_by_step.csv", "01_base_indicators_by_seed.csv",
              "01_base_indicators_summary.csv", "01_base.png"]


@pytest.fixture(scope="module")
def base_run(tmp_path_factory):
    out = tmp_path_factory.mktemp("base_two_seeds")
    run_script(os.path.join(SCRIPTS, "01_base.py"), "--code", CODE, "--output", out, "--seeds", 2)
    return out


def test_base_run_writes_its_five_files(base_run):
    for name in BASE_FILES:
        assert os.path.getsize(base_run / name) > 0, name


def test_base_run_has_120_points_per_seed_and_conserves_the_population(base_run):
    raw = pd.read_csv(base_run / "01_base_raw.csv")
    assert sorted(raw.seed.unique()) == [1, 2]
    assert len(raw) == 240
    for _, g in raw.groupby("seed"):
        assert g.t.tolist() == list(range(120))
    assert (raw[STATES].sum(axis=1) == 1000).all()
    assert (raw.MEMBERSHIP == raw.ENTHUSIAST + raw.DISCIPLE).all()


def test_base_run_of_each_seed_equals_a_separate_run_of_that_seed(base_run):
    # Seed 2 runs after seed 1 in the same process. Nothing of the first run may reach the second.
    raw = pd.read_csv(base_run / "01_base_raw.csv")
    for seed in (1, 2):
        alone, _ = run_series(seed)
        in_file = raw[raw.seed == seed].reset_index(drop=True)
        assert (in_file[STATES].to_numpy() == alone[STATES].to_numpy()).all(), seed
    assert not (raw[raw.seed == 1][STATES].to_numpy() == raw[raw.seed == 2][STATES].to_numpy()).all()


def test_base_summary_and_indicators_agree_with_the_raw_series(base_run):
    raw = pd.read_csv(base_run / "01_base_raw.csv")
    summary = pd.read_csv(base_run / "01_base_summary_by_step.csv")
    by_step = raw.groupby("t").MEMBERSHIP
    assert np.allclose(summary.MEMBERSHIP_mean, by_step.mean().round(3))
    assert np.allclose(summary.MEMBERSHIP_std, by_step.std().round(3))
    assert (summary.MEMBERSHIP_min == by_step.min().values).all()
    assert (summary.MEMBERSHIP_max == by_step.max().values).all()
    indicators = pd.read_csv(base_run / "01_base_indicators_by_seed.csv").set_index("seed")
    for seed, g in raw.groupby("seed"):
        g = g.reset_index(drop=True)
        row = indicators.loc[seed]
        assert row.initial_membership == g.MEMBERSHIP.iloc[0]
        assert row.peak_membership == g.MEMBERSHIP.max()
        assert row.t_peak == g.MEMBERSHIP.idxmax()
        assert row.final_membership == g.MEMBERSHIP.iloc[119]
        assert row.final_enthusiasts + row.final_disciples + row.final_inactive + row.final_non_believers == 1000


def test_base_run_repeats_and_a_third_seed_does_not_change_the_first_two(base_run, tmp_path):
    run_script(os.path.join(SCRIPTS, "01_base.py"), "--code", CODE, "--output", tmp_path, "--seeds", 3)
    first = pd.read_csv(base_run / "01_base_raw.csv")
    second = pd.read_csv(tmp_path / "01_base_raw.csv")
    assert sorted(second.seed.unique()) == [1, 2, 3]
    assert second[second.seed <= 2].reset_index(drop=True).equals(first)
    third = second[second.seed == 3][STATES].to_numpy()
    assert not (third == first[first.seed == 1][STATES].to_numpy()).all()


def test_base_run_with_a_missing_code_folder_fails_and_writes_no_result(tmp_path):
    done = run_script(os.path.join(SCRIPTS, "01_base.py"), "--code", tmp_path / "no_such_folder",
                      "--output", tmp_path / "out", check=False)
    assert done.returncode != 0
    assert not (tmp_path / "out" / "01_base_raw.csv").exists()


def test_base_run_without_the_required_arguments_fails():
    assert run_script(os.path.join(SCRIPTS, "01_base.py"), check=False).returncode != 0


def test_fitness_against_the_target_of_the_base_run_prefers_the_true_parameters(base_run, monkeypatch):
    # The same steps as the recovery experiment: the mean series of the base run becomes the target,
    # and the fitness function of the repository is applied as it is, with 1,000 agents.
    import ga_calibration as cg
    target = pd.read_csv(base_run / "01_base_summary_by_step.csv")["MEMBERSHIP_mean"].values
    assert len(target) == cg.NUM_STEPS
    monkeypatch.setattr(cg, "TARGET_SERIES", target)
    random.seed(42)
    np.random.seed(42)
    true_fitness = cg.evaluate_fitness([0.05, 12, 3, 0.05, 0.01])[0]
    random.seed(7)
    np.random.seed(7)
    assert cg.evaluate_fitness([0.05, 12, 3, 0.05, 0.01])[0] == true_fitness
    far = [cg.evaluate_fitness(genes)[0] for genes in ([0.20, 12, 3, 0.05, 0.0], [0.001, 12, 3, 0.05, 0.05])]
    assert np.isfinite(true_fitness)
    assert all(true_fitness < value for value in far)
    # independent computation of the same fitness, without the calibration module
    expected = np.mean([np.sqrt(np.mean((run_series(42 + i)[0][["ENTHUSIAST", "DISCIPLE"]].sum(axis=1).values - target) ** 2))
                        for i in range(3)])
    assert true_fitness == pytest.approx(expected, rel=1e-12)


def test_verification_program_runs_on_the_code_of_this_repository(tmp_path):
    done = run_script(os.path.join(SCRIPTS, "00_verification.py"), "--code", CODE,
                      "--output", tmp_path / "00_verification.json", check=False)
    assert done.returncode == 0, done.stderr[-500:]


def test_verification_program_reports_the_corrected_model_from_start_to_end(tmp_path):
    # The program runs as in the README and its output file is read back. The corrected model makes
    # one sweep per call, has no simulator and repeats with the model seed alone.
    output = tmp_path / "00_verification.json"
    done = run_script(os.path.join(SCRIPTS, "00_verification.py"), "--code", CODE, "--output", output)
    with open(output) as f:
        report = json.load(f)
    assert json.loads(done.stdout) == report
    assert report["sweeps_per_step_call_(5_first_calls)"] == [1.0] * 5
    assert report["model.steps_after_5_calls"] == 5
    assert report["simulator.time_after_5_calls"] is None
    assert report["population_conservation"] is True
    assert report["series_rows"] == 120
    assert report["default_network"]["degree_mean"] == 4.0
    assert report["same_global_and_model_seed_reproduces"] is True
    assert report["model_seed_alone_reproduces"] is True
    assert report["mean_time_per_simulation_s"] > 0
