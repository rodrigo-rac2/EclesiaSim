"""Unit tests of the agent and of its four transition rules.

The model generator is replaced by scripted draws, so each test decides the
outcome of every draw and counts how many draws the rules made.
"""
import pytest

import agents
import model as mod
from agents import DISCIPLE, ENTHUSIAST, INACTIVE, NON_BELIEVER
from helpers import tiny_model

NO = 0.999  # a draw that never triggers a rule with a probability below 1


@pytest.mark.parametrize("state, expected_time", [
    (ENTHUSIAST, 0), (NON_BELIEVER, -1), (DISCIPLE, -1), (INACTIVE, -1)])
def test_new_agent_starts_the_enthusiasm_clock_only_as_enthusiast(state, expected_time):
    m = mod.EclesiaSimModel(num_agents=4, network_topology="star", seed=1)
    a = agents.CongregantAgent(7, m, state)
    assert (a.state, a.enthusiast_time, a.unique_id, a.connection_degree) == (state, expected_time, 7, 0)


def test_update_isolation_reads_the_degree_from_the_network():
    m = tiny_model([NON_BELIEVER] * 4, [(0, 1), (0, 2), (0, 3)])
    center, leaf = m.congregant_agents[0], m.congregant_agents[3]
    center.update_isolation()
    leaf.update_isolation()
    assert (center.connection_degree, leaf.connection_degree) == (3, 1)
    m.G.remove_edge(0, 3)
    center.update_isolation()
    assert center.connection_degree == 2
    m.G.remove_node(3)
    leaf.update_isolation()
    assert leaf.connection_degree == 0


@pytest.mark.parametrize("state", [NON_BELIEVER, INACTIVE])
def test_non_member_does_nothing_and_draws_no_number(state):
    m = tiny_model([state, NON_BELIEVER, ENTHUSIAST], [(0, 1), (0, 2)], draws=[], beta=1.0, p_exit=1.0)
    m.congregant_agents[0].step()
    assert [a.state for a in m.congregant_agents] == [state, NON_BELIEVER, ENTHUSIAST]
    assert m.congregant_agents[0].enthusiast_time == -1
    assert m.random.calls == 0


@pytest.mark.parametrize("state", [ENTHUSIAST, DISCIPLE])
def test_rule1_member_exits_when_the_draw_is_below_p_exit(state):
    m = tiny_model([state], [], draws=[0.0099], p_exit=0.01)
    agent = m.congregant_agents[0]
    agent.step()
    assert (agent.state, agent.enthusiast_time) == (INACTIVE, -1)
    assert m.random.calls == 1


def test_rule1_draw_equal_to_p_exit_does_not_exit():
    # delta = -1: nobody counts as isolated, so only the first exit draw exists.
    m = tiny_model([DISCIPLE], [], draws=[0.01], p_exit=0.01, delta=-1)
    m.congregant_agents[0].step()
    assert m.congregant_agents[0].state == DISCIPLE
    assert m.random.calls == 1


def test_rule2_member_with_degree_equal_to_delta_gets_a_second_exit_draw():
    m = tiny_model([DISCIPLE, NON_BELIEVER, NON_BELIEVER], [(0, 1), (0, 2)], draws=[NO, 0.0], p_exit=0.01, delta=2)
    m.congregant_agents[0].step()
    assert m.congregant_agents[0].state == INACTIVE
    assert m.random.calls == 2


def test_rule2_member_with_degree_above_delta_gets_only_one_exit_draw():
    m = tiny_model([DISCIPLE, NON_BELIEVER, NON_BELIEVER, NON_BELIEVER], [(0, 1), (0, 2), (0, 3)],
                   draws=[NO], p_exit=0.01, delta=2)
    m.congregant_agents[0].step()
    assert m.congregant_agents[0].state == DISCIPLE
    assert m.random.calls == 1


def test_rule2_second_draw_equal_to_p_exit_does_not_exit():
    m = tiny_model([DISCIPLE], [], draws=[NO, 0.01], p_exit=0.01, delta=3)
    m.congregant_agents[0].step()
    assert m.congregant_agents[0].state == DISCIPLE
    assert m.random.calls == 2


def test_rule3_enthusiast_becomes_disciple_only_when_the_clock_reaches_tau():
    m = tiny_model([ENTHUSIAST], [], draws=[NO] * 3, tau=3, delta=-1)
    agent = m.congregant_agents[0]
    observed = []
    for _ in range(3):
        agent.step()
        observed.append((agent.state, agent.enthusiast_time))
    assert observed == [(ENTHUSIAST, 1), (ENTHUSIAST, 2), (DISCIPLE, -1)]


def test_rule3_disciple_clock_does_not_run():
    m = tiny_model([DISCIPLE], [], draws=[NO] * 5, tau=2, delta=-1)
    agent = m.congregant_agents[0]
    for _ in range(5):
        agent.step()
    assert (agent.state, agent.enthusiast_time) == (DISCIPLE, -1)


def test_rule3_comes_before_rule4_so_a_new_disciple_does_not_convert():
    m = tiny_model([ENTHUSIAST, NON_BELIEVER], [(0, 1)], draws=[NO], tau=1, beta=1.0, delta=-1)
    m.congregant_agents[0].step()
    assert [a.state for a in m.congregant_agents] == [DISCIPLE, NON_BELIEVER]
    assert m.random.calls == 1


def test_rule4_enthusiast_converts_a_neighbor_when_the_draw_is_below_beta():
    m = tiny_model([ENTHUSIAST, NON_BELIEVER], [(0, 1)], draws=[NO, 0.0499], beta=0.05, delta=-1)
    m.congregant_agents[0].step()
    neighbor = m.congregant_agents[1]
    assert (neighbor.state, neighbor.enthusiast_time) == (ENTHUSIAST, 0)


def test_rule4_draw_equal_to_beta_does_not_convert():
    m = tiny_model([ENTHUSIAST, NON_BELIEVER], [(0, 1)], draws=[NO, 0.05], beta=0.05, delta=-1)
    m.congregant_agents[0].step()
    neighbor = m.congregant_agents[1]
    assert (neighbor.state, neighbor.enthusiast_time) == (NON_BELIEVER, -1)


def test_rule4_makes_one_draw_per_non_believer_neighbor_and_leaves_the_others():
    states = [ENTHUSIAST, NON_BELIEVER, DISCIPLE, INACTIVE, ENTHUSIAST, NON_BELIEVER]
    edges = [(0, i) for i in range(1, 6)]
    # one exit draw, then one draw for each of the two non-believers: the first converts, the second does not
    m = tiny_model(states, edges, draws=[NO, 0.0, NO], beta=0.5, delta=-1)
    m.congregant_agents[4].enthusiast_time = 5
    m.congregant_agents[0].step()
    assert [a.state for a in m.congregant_agents] == [ENTHUSIAST, ENTHUSIAST, DISCIPLE, INACTIVE, ENTHUSIAST, NON_BELIEVER]
    assert m.congregant_agents[4].enthusiast_time == 5
    assert m.random.calls == 3


def test_rule4_disciple_does_not_convert():
    m = tiny_model([DISCIPLE, NON_BELIEVER], [(0, 1)], draws=[NO], beta=1.0, delta=-1)
    m.congregant_agents[0].step()
    assert m.congregant_agents[1].state == NON_BELIEVER
    assert m.random.calls == 1


def test_rule4_ignores_a_network_node_without_an_agent():
    m = tiny_model([ENTHUSIAST, NON_BELIEVER], [(0, 1), (0, 99)], draws=[NO, 0.0], beta=0.5, delta=-1)
    m.congregant_agents[0].step()
    assert m.congregant_agents[1].state == ENTHUSIAST
    assert m.random.calls == 2


def test_member_that_exits_does_not_convert_in_the_same_step():
    m = tiny_model([ENTHUSIAST, NON_BELIEVER], [(0, 1)], draws=[0.0], beta=1.0, p_exit=0.01)
    m.congregant_agents[0].step()
    assert [a.state for a in m.congregant_agents] == [INACTIVE, NON_BELIEVER]
    assert m.random.calls == 1


def test_model_step_sweeps_in_id_order_so_a_convert_with_a_higher_id_acts_in_the_same_call():
    # Agent 0 converts agent 1, which acts in the same call of step() and converts agent 2,
    # which also acts in it. Along increasing ids, the conversion crosses two links in one call.
    m = tiny_model([ENTHUSIAST, NON_BELIEVER, NON_BELIEVER], [(0, 1), (1, 2)],
                   draws=[NO, 0.0, NO, 0.0, NO], beta=0.5, delta=-1)
    m.step()
    assert [a.state for a in m.congregant_agents] == [ENTHUSIAST, ENTHUSIAST, ENTHUSIAST]
    assert [a.enthusiast_time for a in m.congregant_agents] == [1, 1, 1]
    assert m.random.calls == 5


def test_model_step_sweeps_in_id_order_so_a_convert_with_a_lower_id_waits_for_the_next_call():
    m = tiny_model([NON_BELIEVER, NON_BELIEVER, ENTHUSIAST], [(0, 1), (1, 2)],
                   draws=[NO, 0.0], beta=0.5, delta=-1)
    m.step()
    assert [a.state for a in m.congregant_agents] == [NON_BELIEVER, ENTHUSIAST, ENTHUSIAST]
    assert [a.enthusiast_time for a in m.congregant_agents] == [-1, 0, 1]
    assert m.random.calls == 2
