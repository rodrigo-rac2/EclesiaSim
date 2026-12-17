"""Helpers shared by the unit and integration tests."""
import networkx as nx

import model as mod

STATES = ["NON_BELIEVER", "ENTHUSIAST", "DISCIPLE", "INACTIVE"]


class ScriptedRandom:
    """Stands in for the model generator and returns the given draws in order.

    A test that makes the code draw more numbers than it was given fails with
    IndexError, and `calls` tells how many draws the code made.
    """

    def __init__(self, draws):
        self.draws = list(draws)
        self.calls = 0

    def random(self):
        self.calls += 1
        return self.draws.pop(0)


def tiny_model(states, edges, draws=(), **params):
    """Model with one agent per given state, the given edges and scripted draws."""
    m = mod.EclesiaSimModel(num_agents=len(states), network_topology="star",
                            initial_proportion=0.0, seed=1, **params)
    g = nx.Graph()
    g.add_nodes_from(range(len(states)))
    g.add_edges_from(edges)
    m.G = g
    for agent, state in zip(m.congregant_agents, states):
        agent.state = state
        agent.enthusiast_time = 0 if state == "ENTHUSIAST" else -1
    m.random = ScriptedRandom(draws)
    return m


def run_series(seed, points=120, **params):
    """Initial collection and (points - 1) calls to step(), each followed by a collection."""
    m = mod.EclesiaSimModel(seed=seed, **params)
    m.datacollector.collect(m)
    for _ in range(points - 1):
        m.step()
        m.datacollector.collect(m)
    return m.datacollector.get_model_vars_dataframe().reset_index(drop=True), m


def run_script(script, *args, check=True):
    """Run one experiment program in its own process, from its own folder, with the test interpreter."""
    import os
    import subprocess
    import sys

    env = dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run([sys.executable, os.path.basename(script), *map(str, args)],
                          cwd=os.path.dirname(script), env=env, capture_output=True, text=True)
    if check:
        assert done.returncode == 0, f"{os.path.basename(script)} failed:\n{done.stderr[-3000:]}"
    return done
