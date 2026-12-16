"""Adaptador: exemplo virus_on_network distribuido com o Mesa.

O modelo e importado do pacote instalado (Mesa 3.5.4) ou, com MESA_FONTE apontando
para um clone do repositorio, do ramo principal. Nada e alterado no modelo.
NUM_NODES vem da variavel de ambiente VIRUS_NUM_NODES (padrao do simulador: 10).
"""
import os
import sys

if os.environ.get("MESA_FONTE"):
    sys.path.insert(0, os.environ["MESA_FONTE"])

from mesa.examples.basic.virus_on_network import agents as agentes_mod  # noqa: E402
from mesa.examples.basic.virus_on_network import model as modelo_mod  # noqa: E402

NUM_NODES = int(os.environ.get("VIRUS_NUM_NODES", "10"))
NOME = "mesa_virus" + ("" if NUM_NODES == 10 else f"_n{NUM_NODES}") + ("_main" if os.environ.get("MESA_FONTE") else "")
SERIE = "Infected"
ESTADOS = ["Susceptible", "Infected", "Resistant"]
PONTOS = 120
# nome, valor verdadeiro (padrao), limite inferior, limite superior, inteiro
PARAMS = [
    ("virus_spread_chance", 0.4, 0.0, 1.0, False),
    ("virus_check_frequency", 0.4, 0.0, 1.0, False),
    ("recovery_chance", 0.3, 0.0, 1.0, False),
    ("gain_resistance_chance", 0.5, 0.0, 1.0, False),
    ("initial_outbreak_size", 1, 0.0, 5.0, True),
]


def construir(params=None, semente=None):
    return modelo_mod.VirusOnNetwork(num_nodes=NUM_NODES, rng=semente, **(params or {}))


def simular(params, semente, pontos=PONTOS, devolver_modelo=False):
    m = construir(params, semente)  # o construtor ja faz a coleta inicial
    for _ in range(pontos - 1):
        m.step()  # cada step() ja faz uma coleta
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    return (df, m) if devolver_modelo else df
