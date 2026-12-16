"""Property tests of COVID-Agent-Based-Model (Bailey) with mesa_SIR 0.0.3.

The correspondence with the ten EclesiaSim tests (T1 to T10) is given in each test.
The tests use the WithSeed subclass of the adapter and fix the global generators, because
the simulator draws with the global generators random and numpy.
"""
import random

import numpy as np

from adapters import covid_abm as ad

POP = ad.DEFAULT["population"]


def run(model_seed, global_state, points=ad.POINTS, with_seed=True, **params):
    random.seed(global_state)
    np.random.seed(global_state)
    return ad.simulate(params, model_seed, points=points, return_model=True, with_seed=with_seed)


def test_c01_state_counts_sum_to_population():  # T1
    df, m = run(1, 1)
    assert (df[ad.STATES].sum(axis=1) == POP).all()


def test_c01b_state_counts_sum_to_population_with_reinfection():  # T1, with reinfection_rate > 0
    df, m = run(1, 1, reinfection_rate=0.5)
    assert (df[ad.STATES].sum(axis=1) == POP).all()


def test_c02_each_step_call_visits_the_living_agents_once(monkeypatch):  # T2
    calls = {"n": 0}
    original = ad.agents_mod.human.step

    def counted(self):
        calls["n"] += 1
        return original(self)

    monkeypatch.setattr(ad.agents_mod.human, "step", counted)
    random.seed(1); np.random.seed(1)
    m = ad.build({}, 1)
    for _ in range(10):
        alive = m.schedule.get_agent_count()
        before = calls["n"]
        m.step()
        assert calls["n"] - before == alive


def test_c03_step_counter_and_collections_equal_the_number_of_calls():  # T3
    random.seed(1); np.random.seed(1)
    m = ad.build({}, 1)
    for _ in range(5):
        m.step()
    assert m.schedule.steps == 5
    assert len(m.datacollector.get_model_vars_dataframe()) == 6


def test_c04_model_seed_reproduces_the_run_with_another_global_state():  # T4
    d1, _ = run(1, 111)
    d2, _ = run(1, 222)
    assert d1[ad.STATES].equals(d2[ad.STATES])


def test_c04b_same_seed_and_same_global_state_reproduce():
    d1, _ = run(1, 111)
    d2, _ = run(1, 111)
    assert d1[ad.STATES].equals(d2[ad.STATES])


def test_c04c_without_the_subclass_the_global_state_reproduces_the_run():
    # documented use: COVID_model() without arguments, with the global generators fixed
    d1, _ = run(None, 111, with_seed=False)
    d2, _ = run(None, 111, with_seed=False)
    assert d1[ad.STATES].equals(d2[ad.STATES])


def test_c05_no_forbidden_transition():  # T5: the dead do not return, and the recovered are not infected with reinfection_rate = 0
    random.seed(1); np.random.seed(1)
    m = ad.build({}, 1)
    everyone = list(m.schedule.agents)
    was_recovered = set()
    alive_before = m.schedule.get_agent_count()
    for _ in range(90):
        m.step()
        assert m.schedule.get_agent_count() <= alive_before
        alive_before = m.schedule.get_agent_count()
        for a in everyone:
            if a.unique_id in was_recovered:
                assert not a.infected
            if a.recovered:
                was_recovered.add(a.unique_id)


def test_c06_degenerate_no_transmission_susceptibles_do_not_change():  # T6
    df, _ = run(1, 1, ptrans=0.0)
    assert df.susceptible.nunique() == 1


def test_c07_extreme_no_lethality_no_dead():  # T7
    df, _ = run(1, 1, death_rate=0.0)
    assert df.dead.max() == 0


def test_c08_extreme_no_initial_infected_nothing_changes():  # T8
    df, _ = run(1, 1, I0=0.0)
    assert df.susceptible.min() == POP


def test_c09_initial_infection_lasts_recovery_days_steps():  # T9
    days = 21
    df, _ = run(1, 1, ptrans=0.0, death_rate=0.0, I0=0.2, recovery_days=days, recovery_sd=0)
    assert int((df.infected == 0).idxmax()) == days


def test_c10_proportion_of_dead_equals_death_rate():
    # README: death_rate = probability of dying after being infected, between progression_period and recovery_days
    rate = ad.DEFAULT["death_rate"]
    df, _ = run(1, 1, ptrans=0.0, I0=1.0, severe=1.0)
    dead = df.dead.iloc[-1] / POP
    se = (rate * (1 - rate) / POP) ** 0.5
    print(f"proportion of dead {dead:.4f}, documented {rate}, standard error {se:.4f}")
    assert abs(dead - rate) <= 4 * se


def test_c11_initial_proportion_of_infected_equals_I0():
    i0 = 0.1
    df, _ = run(1, 1, I0=i0)
    se = (i0 * (1 - i0) / POP) ** 0.5
    assert abs(df.infected.iloc[0] / POP - i0) <= 4 * se
