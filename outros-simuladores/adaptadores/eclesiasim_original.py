"""Adaptador de controle: EclesiaSim na versao original (marca versao-original).

Serve para conferir que comum/ga_comum.py reproduz os numeros da Tabela 2 do artigo.
O codigo e extraido do repositorio dos autores para a pasta de cache com git archive.
"""
import os
import sys

from .base import CACHE

sys.path.insert(0, os.path.join(CACHE, "eclesiasim-versao-original", "eclesiasim"))
import modelo as modelo_mod  # noqa: E402

NOME = "eclesiasim_original"
SERIE = "MEMBRESIA"
PONTOS = 120
PARAMS = [
    ("beta", 0.05, 0.001, 0.20, False),
    ("tau", 12, 1.0, 60.0, True),
    ("delta", 3, 1.0, 10.0, True),
    ("proporcao_inicial", 0.05, 0.01, 0.25, False),
    ("p_saida", 0.01, 0.0, 0.05, False),
]


def simular(params, semente, pontos=PONTOS):
    m = modelo_mod.EclesiaSimModel(num_agentes=1000, topologia_rede="pequeno-mundo", seed=semente, **params)
    m.datacollector.collect(m)
    for _ in range(pontos - 1):
        m.step()
        m.datacollector.collect(m)
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    df["MEMBRESIA"] = df["ENTUSIASTA"] + df["DISCIPULO"]
    return df
