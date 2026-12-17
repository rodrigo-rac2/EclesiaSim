"""Unit tests of the calibration: RMSE, decoding of the chromosome, fitness function and
a small run of the genetic algorithm.

The fitness function always builds a model with 1,000 agents. To keep the tests fast,
the fixture `recorded_models` records the arguments of each construction and then builds
the same model with fewer agents.
"""
import math
import random

import numpy as np
import pytest

import ga_calibration as cg
import model as mod

SMALL = 80
TRUE_GENES = [0.05, 12, 3, 0.05, 0.01]


@pytest.fixture
def recorded_models(monkeypatch):
    calls = []

    def factory(**kwargs):
        calls.append(dict(kwargs))
        kwargs["num_agents"] = SMALL
        return mod.EclesiaSimModel(**kwargs)

    monkeypatch.setattr(cg, "EclesiaSimModel", factory)
    return calls


def membership(seed, **params):
    """Active members (enthusiasts and disciples) in 120 points, computed without the calibration module."""
    m = mod.EclesiaSimModel(num_agents=SMALL, seed=seed, **params)
    series = []
    for i in range(120):
        if i:
            m.step()
        states = [a.state for a in m.congregant_agents]
        series.append(states.count("ENTHUSIAST") + states.count("DISCIPLE"))
    return np.array(series, dtype=float)


def rmse(a, b):
    return float(np.sqrt(np.mean((np.asarray(a, float) - np.asarray(b, float)) ** 2)))


# ---------- compute_rmse

def test_rmse_of_a_known_case():
    assert cg.compute_rmse([0, 0], [3, 4]) == pytest.approx(math.sqrt(12.5), rel=1e-12)


def test_rmse_is_zero_only_for_equal_series():
    assert cg.compute_rmse([5, 7, 9], [5, 7, 9]) == 0.0
    assert cg.compute_rmse([5, 7, 9], [5, 7, 9.5]) > 0.0


def test_rmse_does_not_depend_on_the_order_of_the_arguments_and_grows_with_one_large_error():
    a, b = [1.0, 2.0, 3.0, 4.0], [2.0, 2.0, 5.0, 1.0]
    assert cg.compute_rmse(a, b) == cg.compute_rmse(b, a)
    # one error of 10 weighs more than ten errors of 1: the errors are squared before the mean
    assert cg.compute_rmse([10] + [0] * 9, [0] * 10) > cg.compute_rmse([1] * 10, [0] * 10)


def test_rmse_accepts_numpy_arrays():
    assert cg.compute_rmse(np.array([1.0, 2.0]), np.array([1.0, 4.0])) == pytest.approx(math.sqrt(2.0), rel=1e-12)


@pytest.mark.parametrize("simulated, real", [([1, 2], [1, 2, 3]), ([1, 2, 3], [1, 2]), ([], [1])])
def test_rmse_of_series_with_different_lengths_is_infinite(simulated, real):
    assert cg.compute_rmse(simulated, real) == float("inf")


# ---------- constants cited in the paper

def test_ga_settings_are_the_ones_stated_in_the_paper():
    assert (cg.POPULATION_SIZE, cg.NUM_GENERATIONS, cg.NUM_REPLICATES, cg.NUM_STEPS) == (100, 10, 3, 120)
    assert len(cg.TARGET_SERIES) == 120
    assert cg.toolbox.mutate.keywords["sigma"] == 1.5
    low, high = cg.BOUNDS[4]
    assert cg.toolbox.mutate.keywords["sigma"] / (high - low) == pytest.approx(30)


def test_default_target_is_the_straight_line_from_40_to_600():
    assert (cg.TARGET_SERIES[0], cg.TARGET_SERIES[-1]) == (40.0, 600.0)
    assert np.allclose(np.diff(cg.TARGET_SERIES), 560 / 119)


# ---------- generation of individuals

def test_new_individual_has_five_genes_each_inside_its_own_bounds():
    np.random.seed(0)
    for _ in range(200):
        individual = cg.toolbox.individual()
        assert len(individual) == 5
        for gene, (low, high) in zip(individual, cg.BOUNDS):
            assert low <= gene <= high


def test_new_individuals_cover_the_bounds_of_each_gene():
    np.random.seed(0)
    genes = np.array([cg.toolbox.individual() for _ in range(300)])
    for column, (low, high) in zip(genes.T, cg.BOUNDS):
        width = high - low
        assert column.min() < low + 0.05 * width
        assert column.max() > high - 0.05 * width


# ---------- decoding of the chromosome

def decoded(recorded_models, genes):
    recorded_models.clear()
    cg.evaluate_fitness(genes)
    return recorded_models


def test_genes_inside_the_bounds_reach_the_model_unchanged(recorded_models):
    calls = decoded(recorded_models, [0.07, 20.0, 4.0, 0.12, 0.03])
    assert len(calls) == 3
    for call in calls:
        assert {k: call[k] for k in ("beta", "tau", "delta", "initial_proportion", "p_exit")} == {
            "beta": 0.07, "tau": 20, "delta": 4, "initial_proportion": 0.12, "p_exit": 0.03}
        assert isinstance(call["tau"], int) and isinstance(call["delta"], int)


def test_each_gene_goes_to_its_own_parameter(recorded_models):
    # five values that fit only their own bounds, so a swap of two genes would be clipped and seen
    call = decoded(recorded_models, [0.15, 55.0, 8.0, 0.22, 0.04])[0]
    assert (call["beta"], call["tau"], call["delta"], call["initial_proportion"], call["p_exit"]) == (0.15, 55, 8, 0.22, 0.04)


@pytest.mark.parametrize("genes, expected", [
    ([-5.0, -5.0, -5.0, -5.0, -5.0], (0.001, 1, 1, 0.01, 0.0)),
    ([9.0, 900.0, 90.0, 9.0, 9.0], (0.20, 60, 10, 0.25, 0.05)),
    ([0.001, 1.0, 1.0, 0.01, 0.0], (0.001, 1, 1, 0.01, 0.0)),
    ([0.20, 60.0, 10.0, 0.25, 0.05], (0.20, 60, 10, 0.25, 0.05)),
])
def test_genes_outside_the_bounds_are_clipped_to_the_nearest_bound(recorded_models, genes, expected):
    call = decoded(recorded_models, genes)[0]
    assert (call["beta"], call["tau"], call["delta"], call["initial_proportion"], call["p_exit"]) == expected


@pytest.mark.parametrize("gene, expected", [(12.4, 12), (12.6, 13), (1.49, 1), (59.51, 60), (60.4, 60)])
def test_tau_is_rounded_to_the_nearest_integer(recorded_models, gene, expected):
    assert decoded(recorded_models, [0.05, gene, 3.0, 0.05, 0.01])[0]["tau"] == expected


@pytest.mark.parametrize("gene, expected", [(2.4, 2), (2.6, 3), (9.7, 10), (0.2, 1)])
def test_delta_is_rounded_to_the_nearest_integer(recorded_models, gene, expected):
    assert decoded(recorded_models, [0.05, 12.0, gene, 0.05, 0.01])[0]["delta"] == expected


def test_each_evaluation_runs_three_models_of_1000_agents_with_seeds_42_to_44(recorded_models):
    calls = decoded(recorded_models, TRUE_GENES)
    assert [c["seed"] for c in calls] == [42, 43, 44]
    assert all(c["num_agents"] == 1000 and c["network_topology"] == "small-world" for c in calls)


@pytest.mark.parametrize("genes", [[0.05, 12, 3, 0.05], [0.05, 12, 3, 0.05, 0.01, 0.5], []])
def test_chromosome_with_another_number_of_genes_is_rejected(recorded_models, genes):
    with pytest.raises(ValueError):
        cg.evaluate_fitness(genes)
    assert recorded_models == []


@pytest.mark.xfail(strict=True, reason="A gene that is not a number is not rejected: NaN in beta, in the initial "
                   "proportion or in p_exit gets a finite fitness, and NaN in tau or in delta raises ValueError "
                   "out of the function. Seen only by calling the function directly: crossover and mutation "
                   "of finite genes do not produce NaN.")
@pytest.mark.parametrize("position", range(5))
def test_gene_that_is_not_a_number_gets_infinite_fitness(recorded_models, position):
    genes = list(TRUE_GENES)
    genes[position] = float("nan")
    assert cg.evaluate_fitness(genes) == (float("inf"),)


# ---------- fitness function

def test_fitness_is_the_mean_rmse_of_the_three_replicates(recorded_models):
    params = dict(beta=0.07, tau=20, delta=4, initial_proportion=0.12, p_exit=0.03)
    expected = np.mean([rmse(membership(42 + i, **params), cg.TARGET_SERIES) for i in range(3)])
    fitness = cg.evaluate_fitness([0.07, 20.0, 4.0, 0.12, 0.03])
    assert isinstance(fitness, tuple) and len(fitness) == 1
    assert fitness[0] == pytest.approx(expected, rel=1e-12)


def test_fitness_counts_enthusiasts_and_disciples_and_not_the_other_states(recorded_models, monkeypatch):
    params = dict(beta=0.05, tau=12, delta=3, initial_proportion=0.05, p_exit=0.01)
    monkeypatch.setattr(cg, "NUM_REPLICATES", 1)
    monkeypatch.setattr(cg, "TARGET_SERIES", membership(42, **params))
    assert cg.evaluate_fitness(TRUE_GENES) == (0.0,)


def test_fitness_is_not_zero_against_the_series_of_another_seed(recorded_models, monkeypatch):
    params = dict(beta=0.05, tau=12, delta=3, initial_proportion=0.05, p_exit=0.01)
    monkeypatch.setattr(cg, "NUM_REPLICATES", 1)
    monkeypatch.setattr(cg, "TARGET_SERIES", membership(43, **params))
    assert cg.evaluate_fitness(TRUE_GENES)[0] > 0.0


def test_fitness_changes_with_each_gene(recorded_models):
    base = cg.evaluate_fitness([0.05, 12.0, 3.0, 0.05, 0.01])[0]
    changed = [[0.15, 12.0, 3.0, 0.05, 0.01], [0.05, 40.0, 3.0, 0.05, 0.01], [0.05, 12.0, 8.0, 0.05, 0.01],
               [0.05, 12.0, 3.0, 0.20, 0.01], [0.05, 12.0, 3.0, 0.05, 0.04]]
    values = [cg.evaluate_fitness(genes)[0] for genes in changed]
    assert all(v != base for v in values)
    assert len(set(values)) == 5


def test_fitness_repeats_with_the_global_generators_in_another_state(recorded_models):
    values = []
    for state in (1, 2, 3):
        random.seed(state)
        np.random.seed(state)
        values.append(cg.evaluate_fitness(TRUE_GENES)[0])
    assert values[0] == values[1] == values[2]


def test_evaluation_does_not_touch_the_global_generators(recorded_models):
    random.seed(5)
    np.random.seed(5)
    before_python, before_numpy = random.getstate(), np.random.get_state()[1].copy()
    cg.evaluate_fitness(TRUE_GENES)
    assert random.getstate() == before_python
    assert (np.random.get_state()[1] == before_numpy).all()


def test_fitness_is_infinite_when_the_target_has_another_length(recorded_models, monkeypatch):
    monkeypatch.setattr(cg, "TARGET_SERIES", np.linspace(40, 600, 119))
    assert cg.evaluate_fitness(TRUE_GENES) == (float("inf"),)


def test_fitness_is_infinite_when_the_simulation_fails(monkeypatch):
    def broken(**kwargs):
        raise RuntimeError("simulation failed")

    monkeypatch.setattr(cg, "EclesiaSimModel", broken)
    assert cg.evaluate_fitness(TRUE_GENES) == (float("inf"),)


def test_fitness_is_minimized():
    assert cg.creator.FitnessMin.weights == (-1.0,)
    better, worse = cg.creator.Individual(TRUE_GENES), cg.creator.Individual(TRUE_GENES)
    better.fitness.values, worse.fitness.values = (10.0,), (20.0,)
    assert better.fitness > worse.fitness


# ---------- small run of the genetic algorithm

def small_ga(monkeypatch, seed, population=10, generations=3):
    monkeypatch.setattr(cg, "POPULATION_SIZE", population)
    monkeypatch.setattr(cg, "NUM_GENERATIONS", generations)
    random.seed(seed)
    np.random.seed(seed)
    best, log = cg.main_ga()
    return list(best), best.fitness.values[0], log


@pytest.mark.parametrize("seed", [1, 3])
def test_small_ga_logs_every_generation_and_returns_the_best_ever_seen(recorded_models, monkeypatch, seed):
    # With seed 1 the best individual appears in the last generation. With seed 3 the best of
    # generation 0 is lost in generation 1, because the whole population is replaced.
    best, fitness, log = small_ga(monkeypatch, seed=seed)
    assert log.select("gen") == [0, 1, 2, 3]
    minima = log.select("min")
    assert fitness == min(minima)
    assert all(m <= a for m, a in zip(minima, log.select("avg")))
    assert len(best) == 5
    # the returned fitness belongs to the returned genes
    assert cg.evaluate_fitness(best)[0] == fitness
    # between 10 evaluations (generation 0 only) and 40 (everyone in every generation), three models each
    assert 10 * 3 < len(recorded_models) - 3 <= 40 * 3


def test_small_ga_repeats_with_the_same_seeds_and_changes_with_another_seed(recorded_models, monkeypatch):
    first = small_ga(monkeypatch, seed=1)
    again = small_ga(monkeypatch, seed=1)
    other = small_ga(monkeypatch, seed=2)
    assert first[0] == again[0] and first[1] == again[1]
    assert first[2].select("min") == again[2].select("min")
    assert first[2].select("avg") == again[2].select("avg")
    assert first[0] != other[0]


def test_small_ga_uses_the_target_series_in_force(recorded_models, monkeypatch):
    linear = small_ga(monkeypatch, seed=1)
    monkeypatch.setattr(cg, "TARGET_SERIES", np.full(120, 30.0))
    flat = small_ga(monkeypatch, seed=1)
    assert flat[1] == min(flat[2].select("min"))
    # 80 agents stay far below the line from 40 to 600 and close to a flat line at 30
    assert flat[1] < 40 < linear[1]
