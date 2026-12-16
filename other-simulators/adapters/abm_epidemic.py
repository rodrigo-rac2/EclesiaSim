"""Adaptador: ABM_Epidemic (W. Rodriguez Valcarce, repositorio willyrv/ABM_Epidemic).

O construtor nao recebe seed. A subclasse ComSeed so repassa o argumento seed ao
mecanismo do Mesa (Model.__new__). Nada e alterado no modelo.
"""
import importlib.util
import os

from .base import CACHE

# ABM_EPIDEMIC_REPO permite apontar para a copia com a correcao de uma linha (ver README)
REPO = os.environ.get("ABM_EPIDEMIC_REPO", os.path.join(CACHE, "repos", "abm-epidemic"))
_spec = importlib.util.spec_from_file_location("abm_epidemic_model", os.path.join(REPO, "ABM_epidemic_model", "model.py"))
modelo_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(modelo_mod)
agentes_mod = modelo_mod

NOME = "abm_epidemic" + ("_corrigido" if os.environ.get("ABM_EPIDEMIC_REPO") else "")
SERIE = "Infected"
ESTADOS = ["Susceptibles", "Exposed", "Infected", "Recovered"]
PONTOS = 120
PARAMS = [
    ("infection_rate", 0.05, 0.0, 0.25, False),
    ("first_infection_time", 10, 0.0, 50.0, True),
    ("incubation_period", 20, 0.0, 100.0, True),
    ("recover_period", 100, 0.0, 500.0, True),
]


class ComSeed(modelo_mod.EpidemicModel):
    def __init__(self, seed=None, **kw):
        super().__init__(**kw)


def construir(params=None, semente=None, com_seed=True):
    if com_seed:
        return ComSeed(seed=semente, **(params or {}))
    return modelo_mod.EpidemicModel(**(params or {}))


def simular(params, semente, pontos=PONTOS, devolver_modelo=False, com_seed=True):
    m = construir(params, semente, com_seed)  # o construtor ja faz a coleta inicial
    for _ in range(pontos - 1):
        m.step()  # cada step() ja faz uma coleta
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    return (df, m) if devolver_modelo else df
