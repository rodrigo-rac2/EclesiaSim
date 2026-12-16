"""Property tests of the virus_on_network example of Mesa.

The correspondence with the ten EclesiaSim tests (T1 to T10) is given in each test.
There is no duration parameter in this model, so T9 does not apply.
V11 was written from the history of the source repository (addendum, item 7).
"""
import random

import numpy as np

from adapters import mesa_virus as ad

State = ad.agents_mod.State


def run(model_seed, global_state, points=120, **params):
    random.seed(global_state)
    np.random.seed(global_state)
    return ad.simulate(params, model_seed, points=points, return_model=True)


def test_v01_state_counts_sum_to_population():  # T1
    df, m = run(1, 1)
    assert (df[ad.STATES].sum(axis=1) == ad.NUM_NODES).all()


def test_v02_each_step_call_visits_the_agents_once(monkeypatch):  # T2
    calls = {"n": 0}
    original = ad.agents_mod.VirusAgent.step

    def counted(self):
        calls["n"] += 1
        return original(self)

    monkeypatch.setattr(ad.agents_mod.VirusAgent, "step", counted)
    m = ad.build({}, 1)
    for _ in range(5):
        before = calls["n"]
        m.step()
        assert calls["n"] - before == ad.NUM_NODES


def test_v03_step_counter_and_collections_equal_the_number_of_calls():  # T3
    m = ad.build({}, 1)
    for _ in range(5):
        m.step()
    # Mesa 3 counts the calls in model.steps, and the main branch (Mesa 4) in model.time
    counter = m.steps if hasattr(m, "steps") else m.time
    assert counter == 5
    assert len(m.datacollector.get_model_vars_dataframe()) == 6


def test_v04_model_seed_reproduces_the_run_with_another_global_state():  # T4
    for s in range(1, 11):
        d1, _ = run(s, 111)
        d2, _ = run(s, 222)
        assert d1[ad.STATES].equals(d2[ad.STATES]), f"seed {s}"


def test_v04b_same_seed_and_same_global_state_reproduce_and_different_seeds_differ():
    d1, _ = run(1, 111)
    d2, _ = run(1, 111)
    assert d1[ad.STATES].equals(d2[ad.STATES])
    series = {tuple(run(s, 111)[0][ad.SERIES]) for s in range(1, 11)}
    assert len(series) > 1


def test_v05_no_forbidden_transition():  # T5: the resistant agent is immune and does not change
    forbidden = {(State.RESISTANT, State.SUSCEPTIBLE), (State.RESISTANT, State.INFECTED)}
    observed = set()
    for s in range(1, 21):
        m = ad.build({}, s)
        previous = {a.unique_id: a.state for a in m.agents}
        for _ in range(119):
            m.step()
            current = {a.unique_id: a.state for a in m.agents}
            observed |= {(previous[i], current[i]) for i in current if previous[i] != current[i]}
            previous = current
    assert not (observed & forbidden)


def test_v06_degenerate_no_transmission_infected_do_not_increase():  # T6
    for s in range(1, 11):
        df, _ = run(s, 1, virus_spread_chance=0.0, initial_outbreak_size=3)
        assert (df.Infected.diff().dropna() <= 0).all()


def test_v07_extreme_no_recovery_no_resistant_and_no_drop_in_infected():  # T7
    for s in range(1, 11):
        df, _ = run(s, 1, recovery_chance=0.0)
        assert df.Resistant.max() == 0
        assert (df.Infected.diff().dropna() >= 0).all()


def test_v08_extreme_no_initial_outbreak_nothing_changes():  # T8
    df, _ = run(1, 1, initial_outbreak_size=0)
    assert df.Susceptible.min() == ad.NUM_NODES


def test_v09_extreme_no_resistance_gain_no_resistant():
    for s in range(1, 11):
        df, _ = run(s, 1, gain_resistance_chance=0.0)
        assert df.Resistant.max() == 0


def test_v10_initial_outbreak_has_the_requested_size():
    for k in [1, 3, 5]:
        df, _ = run(1, 1, initial_outbreak_size=k)
        assert df.Infected.iloc[0] == k


def test_v11_mean_network_degree_equals_the_parameter():
    # written from the history of the source repository (addendum, item 7)
    n, degrees = 2000, []
    for s in range(n):
        m = ad.build({}, s)
        degrees.append(np.mean([len(list(c.neighborhood)) for c in m.grid.all_cells]))
    mean, se = np.mean(degrees), np.std(degrees, ddof=1) / np.sqrt(n)
    print(f"mean degree {mean:.4f} standard error {se:.4f}")
    assert abs(mean - 3) <= 4 * se
