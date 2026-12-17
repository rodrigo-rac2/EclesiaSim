"""Property tests of ABM_Epidemic (repository willyrv/ABM_Epidemic).

The correspondence with the ten EclesiaSim tests (T1 to T10) is given in each test.
"""
import random

import numpy as np
import pytest

from adapters import abm_epidemic as ad

N = 100


def run(model_seed, global_state, points=120, with_seed=True, **params):
    random.seed(global_state)
    np.random.seed(global_state)
    return ad.simulate(params, model_seed, points=points, return_model=True, with_seed=with_seed)


def test_e01_state_counts_sum_to_population():  # T1
    df, m = run(1, 1)
    assert (df[ad.STATES].sum(axis=1) == N).all()


def test_e02_each_step_call_visits_the_agents_once(monkeypatch):  # T2
    calls = {"n": 0}
    original = ad.model_mod.Person.step

    def counted(self):
        calls["n"] += 1
        return original(self)

    monkeypatch.setattr(ad.model_mod.Person, "step", counted)
    m = ad.build({}, 1)
    for _ in range(5):
        before = calls["n"]
        m.step()
        assert calls["n"] - before == N


def test_e03_step_counter_and_collections_equal_the_number_of_calls():  # T3
    m = ad.build({}, 1)
    for _ in range(5):
        m.step()
    assert m.schedule.steps == 5
    assert len(m.datacollector.get_model_vars_dataframe()) == 6


def test_e04_model_seed_reproduces_the_run_with_another_global_state():  # T4
    for s in range(1, 11):
        d1, _ = run(s, 111)
        d2, _ = run(s, 222)
        assert d1[ad.STATES].equals(d2[ad.STATES]), f"seed {s}"


def test_e04b_different_seeds_give_different_series():
    series = {tuple(run(s, 111)[0][ad.SERIES]) for s in range(1, 11)}
    assert len(series) > 1


def test_e04c_the_constructor_accepts_seed():
    # direct use of the simulator, without the subclass of the adapter
    ad.model_mod.EpidemicModel(seed=1)


def test_e05_no_forbidden_transition():  # T5
    allowed = {("susceptible", "exposed"), ("exposed", "infected"), ("infected", "recovered")}
    observed = set()
    for s in range(1, 6):
        m = ad.build({}, s)
        ag = list(m.schedule.agents)
        previous = [a.state for a in ag]
        for _ in range(200):
            m.step()
            current = [a.state for a in ag]
            observed |= {(src, dst) for src, dst in zip(previous, current) if src != dst}
            previous = current
    assert observed <= allowed, observed - allowed


def test_e06_degenerate_no_transmission_only_the_first_case_stops_being_susceptible():  # T6
    df, _ = run(1, 1, infection_rate=0.0)
    assert df.Susceptibles.min() >= N - 1


def test_e06b_transmission_grows_with_infection_rate():
    # metamorphic relation: more infection_rate cannot give fewer cases
    cases = {}
    for rate in [0.0, 0.05, 0.5, 1.0]:
        cases[rate] = np.mean([N - run(s, 1, infection_rate=rate)[0].Susceptibles.iloc[-1] for s in range(1, 11)])
    print("final cases by infection_rate:", cases)
    v = [cases[t] for t in [0.0, 0.05, 0.5, 1.0]]
    assert all(a <= b for a, b in zip(v, v[1:]))


def test_e07_extreme_no_recovery_within_the_horizon_no_recovered():  # T7
    df, _ = run(1, 1, recover_period=10_000)
    assert df.Recovered.max() == 0


def test_e08_extreme_no_first_case_nothing_changes():  # T8
    df, _ = run(1, 1, first_infection_time=10_000)
    assert df.Susceptibles.min() == N


@pytest.mark.parametrize("incubation", [2, 20])
def test_e09_incubation_lasts_incubation_period_steps(incubation):  # T9
    df, _ = run(1, 1, N=1, first_infection_time=0, incubation_period=incubation, recover_period=1000)
    assert int((df.Exposed == 1).sum()) == incubation


def test_e09b_the_infectious_phase_lasts_recover_period_steps():  # T9, second duration parameter
    df, _ = run(1, 1, points=200, N=1, first_infection_time=0, incubation_period=20, recover_period=100)
    print("collections as exposed:", int((df.Exposed == 1).sum()), "collections as infected:", int((df.Infected == 1).sum()))
    assert int((df.Infected == 1).sum()) == 100


def test_e10_the_first_case_appears_at_first_infection_time():
    df, _ = run(1, 1, first_infection_time=10)
    first = int((df.Susceptibles < N).idxmax())
    print("first collection with a case:", first)
    assert first in (10, 11)
