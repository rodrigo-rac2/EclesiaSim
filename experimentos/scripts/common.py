"""Funcoes comuns aos experimentos do EclesiaSim.

O caminho da pasta que contem agentes.py e modelo.py chega por argumento.
O codigo do repositorio e importado sem alteracao.
"""
import random
import sys

import numpy as np


def importar_modelo(caminho_codigo):
    if caminho_codigo not in sys.path:
        sys.path.insert(0, caminho_codigo)
    import modelo  # noqa: E402
    return modelo


def rodar(modelo_mod, semente, num_passos=120, **params):
    """Roda uma simulacao com o mesmo protocolo de calibracao_ga.py.

    Protocolo: coleta inicial, depois (num_passos - 1) vezes step() + coleta.
    A semente tambem e aplicada aos geradores globais (random e numpy),
    porque modelo.py gera a rede com networkx sem passar a semente do modelo.
    """
    random.seed(semente)
    np.random.seed(semente)
    m = modelo_mod.EclesiaSimModel(seed=semente, **params)
    m.datacollector.collect(m)
    for _ in range(num_passos - 1):
        m.step()
        m.datacollector.collect(m)
    df = m.datacollector.get_model_vars_dataframe()
    df["MEMBRESIA"] = df["ENTUSIASTA"] + df["DISCIPULO"]
    return df, m
