"""Dez testes de verificacao do EclesiaSim.

Os testes conferem propriedades da execucao, e nao valores esperados de saida.
Cada simulacao segue o protocolo da calibracao: uma coleta inicial e 119 chamadas
de step(), cada uma seguida de uma coleta.
"""
import random

import numpy as np

import agentes
import modelo as mod

ESTADOS = ["NAO_CRENTE", "ENTUSIASTA", "DISCIPULO", "INATIVO"]


def rodar(seed_modelo, estado_global, pontos=120, **params):
    random.seed(estado_global)
    np.random.seed(estado_global)
    m = mod.EclesiaSimModel(seed=seed_modelo, **params)
    m.datacollector.collect(m)
    for _ in range(pontos - 1):
        m.step()
        m.datacollector.collect(m)
    return m.datacollector.get_model_vars_dataframe().reset_index(drop=True), m


def test_t01_soma_dos_estados_igual_a_populacao():
    df, m = rodar(1, 1)
    assert (df[ESTADOS].sum(axis=1) == m.num_agentes).all()


def test_t02_cada_chamada_de_step_percorre_os_agentes_uma_vez(monkeypatch):
    chamadas = {"n": 0}
    original = agentes.FielAgent.step

    def contado(self):
        chamadas["n"] += 1
        return original(self)

    monkeypatch.setattr(agentes.FielAgent, "step", contado)
    m = mod.EclesiaSimModel(seed=1)
    for _ in range(5):
        antes = chamadas["n"]
        m.step()
        assert chamadas["n"] - antes == m.num_agentes


def test_t03_contador_de_passos_igual_ao_numero_de_chamadas():
    m = mod.EclesiaSimModel(seed=1)
    for _ in range(5):
        m.step()
    assert m.steps == 5


def test_t04_seed_do_modelo_repete_a_execucao_com_outro_estado_global():
    d1, _ = rodar(1, 111)
    d2, _ = rodar(1, 222)
    assert d1[ESTADOS].equals(d2[ESTADOS])


def test_t05_nenhuma_transicao_proibida():
    proibidas = {
        ("INATIVO", "NAO_CRENTE"), ("INATIVO", "ENTUSIASTA"), ("INATIVO", "DISCIPULO"),
        ("DISCIPULO", "ENTUSIASTA"), ("DISCIPULO", "NAO_CRENTE"), ("ENTUSIASTA", "NAO_CRENTE"),
    }
    m = mod.EclesiaSimModel(seed=1)
    anterior = [a.estado for a in m.fiel_agents]
    observadas = set()
    for _ in range(119):
        m.step()
        atual = [a.estado for a in m.fiel_agents]
        observadas |= {(de, para) for de, para in zip(anterior, atual) if de != para}
        anterior = atual
    assert not (observadas & proibidas)


def test_t06_degenerado_sem_conversao_os_nao_crentes_nao_mudam():
    df, _ = rodar(1, 1, beta=0.0)
    assert df.NAO_CRENTE.nunique() == 1


def test_t07_extremo_sem_saida_nao_ha_inativos():
    df, _ = rodar(1, 1, p_saida=0.0)
    assert df.INATIVO.max() == 0


def test_t08_extremo_sem_entusiastas_iniciais_nada_muda():
    df, m = rodar(1, 1, proporcao_inicial=0.0)
    assert df.NAO_CRENTE.min() == m.num_agentes


def test_t09_entusiasmo_inicial_dura_tau_chamadas():
    tau = 12
    df, _ = rodar(1, 1, beta=0.0, p_saida=0.0, proporcao_inicial=0.2, tau=tau)
    assert int((df.ENTUSIASTA == 0).idxmax()) == tau


def test_t10_rede_em_estrela_executa_e_conserva_a_populacao():
    df, m = rodar(1, 1, topologia_rede="estrela")
    assert (df[ESTADOS].sum(axis=1) == m.num_agentes).all()
