"""Ten verification tests of EclesiaSim.

The tests check properties of the run, not expected output values.
Each simulation follows the calibration protocol: one initial collection and 119 calls
to step(), each followed by one collection.
"""
import random

import numpy as np

import agents
import model as mod

STATES = ["NON_BELIEVER", "ENTHUSIAST", "DISCIPLE", "INACTIVE"]


def run(model_seed, global_state, points=120, **params):
    random.seed(global_state)
    np.random.seed(global_state)
    m = mod.EclesiaSimModel(seed=model_seed, **params)
    m.datacollector.collect(m)
    for _ in range(points - 1):
        m.step()
        m.datacollector.collect(m)
    return m.datacollector.get_model_vars_dataframe().reset_index(drop=True), m


def test_t01_state_counts_sum_to_population():
    df, m = run(1, 1)
    assert (df[STATES].sum(axis=1) == m.num_agents).all()


def test_t02_each_step_call_visits_the_agents_once(monkeypatch):
    calls = {"n": 0}
    original = agents.CongregantAgent.step

    def counted(self):
        calls["n"] += 1
        return original(self)

    monkeypatch.setattr(agents.CongregantAgent, "step", counted)
    m = mod.EclesiaSimModel(seed=1)
    for _ in range(5):
        before = calls["n"]
        m.step()
        assert calls["n"] - before == m.num_agents


def test_t03_step_counter_equals_the_number_of_calls():
    m = mod.EclesiaSimModel(seed=1)
    for _ in range(5):
        m.step()
    assert m.steps == 5


def test_t04_model_seed_reproduces_the_run_with_another_global_state():
    d1, _ = run(1, 111)
    d2, _ = run(1, 222)
    assert d1[STATES].equals(d2[STATES])


def test_t05_no_forbidden_transition():
    forbidden = {
        ("INACTIVE", "NON_BELIEVER"), ("INACTIVE", "ENTHUSIAST"), ("INACTIVE", "DISCIPLE"),
        ("DISCIPLE", "ENTHUSIAST"), ("DISCIPLE", "NON_BELIEVER"), ("ENTHUSIAST", "NON_BELIEVER"),
    }
    m = mod.EclesiaSimModel(seed=1)
    previous = [a.state for a in m.congregant_agents]
    observed = set()
    for _ in range(119):
        m.step()
        current = [a.state for a in m.congregant_agents]
        observed |= {(src, dst) for src, dst in zip(previous, current) if src != dst}
        previous = current
    assert not (observed & forbidden)


def test_t06_degenerate_no_conversion_non_believers_do_not_change():
    df, _ = run(1, 1, beta=0.0)
    assert df.NON_BELIEVER.nunique() == 1


def test_t07_extreme_no_exit_no_inactive():
    df, _ = run(1, 1, p_exit=0.0)
    assert df.INACTIVE.max() == 0


def test_t08_extreme_no_initial_enthusiasts_nothing_changes():
    df, m = run(1, 1, initial_proportion=0.0)
    assert df.NON_BELIEVER.min() == m.num_agents


def test_t09_initial_enthusiasm_lasts_tau_calls():
    tau = 12
    df, _ = run(1, 1, beta=0.0, p_exit=0.0, initial_proportion=0.2, tau=tau)
    assert int((df.ENTHUSIAST == 0).idxmax()) == tau


def test_t10_star_network_runs_and_conserves_the_population():
    df, m = run(1, 1, network_topology="star")
    assert (df[STATES].sum(axis=1) == m.num_agents).all()
