"""Adaptador: COVID-Agent-Based-Model (M. M. Bailey), com o pacote mesa_SIR 0.0.3.

O modelo le os parametros do dicionario model_params.parameters e o construtor nao
recebe argumentos. O adaptador atualiza o dicionario antes de construir o modelo.
A subclasse ComSeed so repassa o argumento seed ao mecanismo do Mesa (Model.__new__).
"""
import os
import sys

from .base import CACHE

REPO = os.path.join(CACHE, "repos", "covid-abm")
sys.path.insert(0, REPO)

import agent as agentes_mod  # noqa: E402
import model as modelo_mod  # noqa: E402
import model_params  # noqa: E402

PADRAO = dict(model_params.parameters)
NOME = "covid_abm"
SERIE = "infected"
ESTADOS = ["susceptible", "infected", "recovered", "dead"]
PONTOS = PADRAO["steps"] + 1  # 90 passos, 91 pontos
PARAMS = [
    ("ptrans", 0.25, 0.0, 1.0, False),
    ("I0", 0.01, 0.0, 0.05, False),
    ("progression_period", 3, 0.0, 15.0, False),
    ("progression_sd", 2, 0.0, 10.0, False),
    ("reinfection_rate", 0.0, 0.0, 0.05, False),
    ("death_rate", 0.0193, 0.0, 0.0965, False),
    ("recovery_days", 21, 0.0, 105.0, False),
    ("recovery_sd", 7, 0.0, 35.0, False),
    ("severe", 0.18, 0.0, 0.9, False),
]


class ComSeed(modelo_mod.COVID_model):
    def __init__(self, seed=None):
        super().__init__()


def construir(params=None, semente=None, com_seed=True):
    model_params.parameters.clear()
    model_params.parameters.update(PADRAO)
    model_params.parameters.update(params or {})
    return ComSeed(seed=semente) if com_seed else modelo_mod.COVID_model()


def simular(params, semente, pontos=PONTOS, devolver_modelo=False, com_seed=True):
    m = construir(params, semente, com_seed)  # o construtor ja faz a coleta inicial
    for _ in range(pontos - 1):
        m.step()  # cada step() ja faz uma coleta
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    return (df, m) if devolver_modelo else df
