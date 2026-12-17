"""Unit tests of the model: construction, networks, seeds and isolation between runs."""
import inspect
import random

import networkx as nx
import numpy as np
import pytest

import model as mod
from helpers import STATES, run_series, tiny_model


def test_default_parameters_are_the_ones_stated_in_the_paper():
    defaults = {k: p.default for k, p in inspect.signature(mod.EclesiaSimModel.__init__).parameters.items()
                if p.default is not inspect.Parameter.empty}
    assert defaults == {"num_agents": 1000, "network_topology": "small-world", "initial_proportion": 0.05,
                        "p_exit": 0.01, "rewiring_probability": 0.1, "tau": 12, "delta": 3, "beta": 0.05,
                        "seed": None}


def test_agents_are_created_in_id_order_with_one_node_each():
    m = mod.EclesiaSimModel(num_agents=37, seed=3)
    assert [a.unique_id for a in m.congregant_agents] == list(range(37))
    assert sorted(m.G.nodes) == list(range(37))
    assert len(m.agents) == 37


@pytest.mark.parametrize("proportion, enthusiasts", [(0.0, 0), (1.0, 200)])
def test_initial_proportion_at_the_two_ends(proportion, enthusiasts):
    m = mod.EclesiaSimModel(num_agents=200, initial_proportion=proportion, seed=5)
    states = [a.state for a in m.congregant_agents]
    assert states.count("ENTHUSIAST") == enthusiasts
    assert states.count("NON_BELIEVER") == 200 - enthusiasts


def test_initial_enthusiasts_start_the_clock_and_the_others_do_not():
    m = mod.EclesiaSimModel(num_agents=300, initial_proportion=0.3, seed=5)
    states = {a.state for a in m.congregant_agents}
    assert states == {"ENTHUSIAST", "NON_BELIEVER"}
    assert all(a.enthusiast_time == (0 if a.state == "ENTHUSIAST" else -1) for a in m.congregant_agents)


def test_initial_proportion_changes_the_number_of_initial_enthusiasts():
    counts = [sum(a.state == "ENTHUSIAST" for a in mod.EclesiaSimModel(num_agents=2000, initial_proportion=p, seed=9).congregant_agents)
              for p in (0.05, 0.25, 0.75)]
    # with 2,000 agents, each count stays within 5 standard deviations of its expected value
    for count, p in zip(counts, (0.05, 0.25, 0.75)):
        assert abs(count - 2000 * p) < 5 * (2000 * p * (1 - p)) ** 0.5
    assert counts[0] < counts[1] < counts[2]


def test_small_world_network_has_four_neighbors_per_node_on_average():
    m = mod.EclesiaSimModel(num_agents=500, seed=2)
    assert m.G.number_of_nodes() == 500
    assert m.G.number_of_edges() == 1000


def test_small_world_without_rewiring_is_the_ring_with_four_neighbors():
    m = mod.EclesiaSimModel(num_agents=50, rewiring_probability=0.0, seed=2)
    assert all(d == 4 for _, d in m.G.degree())
    assert set(m.G.neighbors(0)) == {1, 2, 48, 49}


def test_rewiring_probability_changes_the_network():
    ring = mod.EclesiaSimModel(num_agents=200, rewiring_probability=0.0, seed=2)
    default = mod.EclesiaSimModel(num_agents=200, seed=2)
    full = mod.EclesiaSimModel(num_agents=200, rewiring_probability=1.0, seed=2)
    changed_default = len(set(ring.G.edges) - set(default.G.edges))
    changed_full = len(set(ring.G.edges) - set(full.G.edges))
    assert 0 < changed_default < changed_full


def test_star_network_has_agent_zero_at_the_center():
    m = mod.EclesiaSimModel(num_agents=30, network_topology="star", seed=2)
    degrees = dict(m.G.degree())
    assert degrees[0] == 29
    assert all(degrees[i] == 1 for i in range(1, 30))


def test_unknown_topology_is_rejected():
    with pytest.raises(ValueError):
        mod.EclesiaSimModel(num_agents=10, network_topology="ring", seed=1)


def test_small_world_needs_at_least_four_agents():
    assert mod.EclesiaSimModel(num_agents=4, seed=1).G.number_of_edges() == 6
    with pytest.raises(nx.NetworkXError):
        mod.EclesiaSimModel(num_agents=3, seed=1)


@pytest.mark.parametrize("topology", ["small-world", "star"])
def test_population_without_agents_is_rejected(topology):
    with pytest.raises(nx.NetworkXError):
        mod.EclesiaSimModel(num_agents=0, network_topology=topology, seed=1)


@pytest.mark.xfail(strict=True, reason="The model does not validate its parameters: a probability outside "
                   "[0, 1] or a tau below 1 is accepted and the run goes on. Seen only by calling the "
                   "constructor directly, the calibration clips its values before the call.")
@pytest.mark.parametrize("params", [{"p_exit": 1.5}, {"p_exit": -0.1}, {"beta": -1.0}, {"beta": 2.0},
                                    {"initial_proportion": 2.0}, {"initial_proportion": -1.0},
                                    {"rewiring_probability": 2.0}, {"tau": 0}, {"tau": -3}])
def test_parameters_outside_their_range_are_rejected(params):
    with pytest.raises(ValueError):
        mod.EclesiaSimModel(num_agents=50, seed=1, **params)


def test_same_seed_gives_the_same_network_and_the_same_series():
    d1, m1 = run_series(11, points=40, num_agents=300)
    d2, m2 = run_series(11, points=40, num_agents=300)
    assert sorted(m1.G.edges) == sorted(m2.G.edges)
    assert d1.equals(d2)


def test_different_seeds_give_different_networks_and_series():
    runs = [run_series(seed, points=40, num_agents=300) for seed in (1, 2, 3, 4)]
    assert len({tuple(sorted(m.G.edges)) for _, m in runs}) == 4
    assert len({tuple(df[STATES].to_numpy().ravel()) for df, _ in runs}) == 4


def test_run_does_not_touch_the_global_generators():
    random.seed(123)
    np.random.seed(123)
    before_python = random.getstate()
    before_numpy = np.random.get_state()[1].copy()
    run_series(7, points=30, num_agents=200)
    run_series(8, points=30, num_agents=50, network_topology="star")
    assert random.getstate() == before_python
    assert (np.random.get_state()[1] == before_numpy).all()


def test_two_models_stepped_in_turns_match_the_same_models_run_alone():
    alone_a, _ = run_series(21, points=30, num_agents=200)
    alone_b, _ = run_series(22, points=30, num_agents=200, beta=0.2)
    a = mod.EclesiaSimModel(seed=21, num_agents=200)
    b = mod.EclesiaSimModel(seed=22, num_agents=200, beta=0.2)
    a.datacollector.collect(a)
    b.datacollector.collect(b)
    for _ in range(29):
        a.step()
        b.step()
        a.datacollector.collect(a)
        b.datacollector.collect(b)
    assert a.datacollector.get_model_vars_dataframe().reset_index(drop=True).equals(alone_a)
    assert b.datacollector.get_model_vars_dataframe().reset_index(drop=True).equals(alone_b)
    assert not set(map(id, a.congregant_agents)) & set(map(id, b.congregant_agents))
    assert a.G is not b.G


def test_a_run_does_not_change_the_next_run_with_another_configuration():
    reference, _ = run_series(31, points=30, num_agents=200)
    run_series(99, points=30, num_agents=80, network_topology="star", beta=1.0, p_exit=0.5, tau=2)
    again, _ = run_series(31, points=30, num_agents=200)
    assert again.equals(reference)


def test_step_changes_the_states_but_does_not_collect():
    m = mod.EclesiaSimModel(num_agents=100, initial_proportion=0.5, beta=0.5, seed=1)
    for _ in range(3):
        m.step()
    assert len(m.datacollector.get_model_vars_dataframe()) == 0
    m.datacollector.collect(m)
    m.datacollector.collect(m)
    assert len(m.datacollector.get_model_vars_dataframe()) == 2


def test_collect_stocks_counts_each_state():
    states = ["NON_BELIEVER"] * 4 + ["ENTHUSIAST"] * 3 + ["DISCIPLE"] * 2 + ["INACTIVE"]
    m = tiny_model(states, [])
    assert mod.collect_stocks(m) == {"NON_BELIEVER": 4, "ENTHUSIAST": 3, "DISCIPLE": 2, "INACTIVE": 1,
                                     "TOTAL_CHECKED": 10}
    m.datacollector.collect(m)
    row = m.datacollector.get_model_vars_dataframe().iloc[0].to_dict()
    assert row == {"NON_BELIEVER": 4, "ENTHUSIAST": 3, "DISCIPLE": 2, "INACTIVE": 1, "TOTAL_CHECKED": 10}


def test_without_exit_disciples_never_decrease_and_non_believers_never_increase():
    df, _ = run_series(4, points=60, num_agents=300, p_exit=0.0, beta=0.2, tau=5)
    assert (df.DISCIPLE.diff().dropna() >= 0).all()
    assert (df.NON_BELIEVER.diff().dropna() <= 0).all()
    assert df.DISCIPLE.iloc[-1] > 0
    assert df.NON_BELIEVER.iloc[-1] < df.NON_BELIEVER.iloc[0]


def test_inactive_never_decrease():
    df, _ = run_series(4, points=60, num_agents=300, p_exit=0.1, beta=0.2)
    assert (df.INACTIVE.diff().dropna() >= 0).all()
    assert df.INACTIVE.iloc[-1] > 0


def test_without_conversion_and_exit_every_initial_enthusiast_ends_as_disciple():
    df, _ = run_series(6, points=10, num_agents=300, beta=0.0, p_exit=0.0, initial_proportion=0.4, tau=4)
    initial = int(df.ENTHUSIAST.iloc[0])
    assert initial > 0
    assert df.ENTHUSIAST.tolist()[:5] == [initial, initial, initial, initial, 0]
    assert df.DISCIPLE.tolist()[:5] == [0, 0, 0, 0, initial]


def test_with_tau_one_nobody_is_converted_even_with_certain_conversion():
    # The enthusiast tries to convert in tau - 1 steps. With tau = 1 there is no such step.
    df, _ = run_series(6, points=10, num_agents=300, beta=1.0, p_exit=0.0, initial_proportion=0.4, tau=1)
    assert df.NON_BELIEVER.nunique() == 1
    assert df.ENTHUSIAST.iloc[1] == 0


def test_with_certain_exit_every_member_is_inactive_after_one_step():
    df, _ = run_series(6, points=3, num_agents=300, p_exit=1.0, initial_proportion=0.4, beta=1.0)
    initial = int(df.ENTHUSIAST.iloc[0])
    assert df.INACTIVE.tolist() == [0, initial, initial]
    assert df.NON_BELIEVER.nunique() == 1


def test_star_with_enthusiast_center_and_certain_conversion_converts_everyone_in_one_step():
    m = tiny_model(["ENTHUSIAST"] + ["NON_BELIEVER"] * 5, [(0, i) for i in range(1, 6)], beta=1.0, p_exit=0.0, tau=50)
    m.random = random.Random(1)
    m.step()
    assert [a.state for a in m.congregant_agents] == ["ENTHUSIAST"] * 6
