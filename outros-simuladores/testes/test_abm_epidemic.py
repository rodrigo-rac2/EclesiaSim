"""Testes de propriedades do ABM_Epidemic (repositorio willyrv/ABM_Epidemic).

Correspondencia com os dez testes do EclesiaSim (T1 a T10) indicada em cada teste.
"""
import random

import numpy as np
import pytest

from adaptadores import abm_epidemic as ad

N = 100


def rodar(seed_modelo, estado_global, pontos=120, com_seed=True, **params):
    random.seed(estado_global)
    np.random.seed(estado_global)
    return ad.simular(params, seed_modelo, pontos=pontos, devolver_modelo=True, com_seed=com_seed)


def test_e01_soma_dos_estados_igual_a_populacao():  # T1
    df, m = rodar(1, 1)
    assert (df[ad.ESTADOS].sum(axis=1) == N).all()


def test_e02_cada_chamada_de_step_percorre_os_agentes_uma_vez(monkeypatch):  # T2
    chamadas = {"n": 0}
    original = ad.modelo_mod.Person.step

    def contado(self):
        chamadas["n"] += 1
        return original(self)

    monkeypatch.setattr(ad.modelo_mod.Person, "step", contado)
    m = ad.construir({}, 1)
    for _ in range(5):
        antes = chamadas["n"]
        m.step()
        assert chamadas["n"] - antes == N


def test_e03_contador_de_passos_e_coletas_iguais_ao_numero_de_chamadas():  # T3
    m = ad.construir({}, 1)
    for _ in range(5):
        m.step()
    assert m.schedule.steps == 5
    assert len(m.datacollector.get_model_vars_dataframe()) == 6


def test_e04_seed_do_modelo_repete_a_execucao_com_outro_estado_global():  # T4
    for s in range(1, 11):
        d1, _ = rodar(s, 111)
        d2, _ = rodar(s, 222)
        assert d1[ad.ESTADOS].equals(d2[ad.ESTADOS]), f"seed {s}"


def test_e04b_seeds_diferentes_dao_series_diferentes():
    series = {tuple(rodar(s, 111)[0][ad.SERIE]) for s in range(1, 11)}
    assert len(series) > 1


def test_e04c_o_construtor_aceita_seed():
    # uso direto do simulador, sem a subclasse do adaptador
    ad.modelo_mod.EpidemicModel(seed=1)


def test_e05_nenhuma_transicao_proibida():  # T5
    permitidas = {("susceptible", "exposed"), ("exposed", "infected"), ("infected", "recovered")}
    observadas = set()
    for s in range(1, 6):
        m = ad.construir({}, s)
        ag = list(m.schedule.agents)
        anterior = [a.state for a in ag]
        for _ in range(200):
            m.step()
            atual = [a.state for a in ag]
            observadas |= {(de, para) for de, para in zip(anterior, atual) if de != para}
            anterior = atual
    assert observadas <= permitidas, observadas - permitidas


def test_e06_degenerado_sem_transmissao_so_o_primeiro_caso_deixa_de_ser_suscetivel():  # T6
    df, _ = rodar(1, 1, infection_rate=0.0)
    assert df.Susceptibles.min() >= N - 1


def test_e06b_a_transmissao_cresce_com_infection_rate():
    # relacao metamorfica: mais infection_rate nao pode dar menos casos
    casos = {}
    for taxa in [0.0, 0.05, 0.5, 1.0]:
        casos[taxa] = np.mean([N - rodar(s, 1, infection_rate=taxa)[0].Susceptibles.iloc[-1] for s in range(1, 11)])
    print("casos ao final por infection_rate:", casos)
    v = [casos[t] for t in [0.0, 0.05, 0.5, 1.0]]
    assert all(a <= b for a, b in zip(v, v[1:]))


def test_e07_extremo_sem_recuperacao_no_horizonte_nao_ha_recuperados():  # T7
    df, _ = rodar(1, 1, recover_period=10_000)
    assert df.Recovered.max() == 0


def test_e08_extremo_sem_primeiro_caso_nada_muda():  # T8
    df, _ = rodar(1, 1, first_infection_time=10_000)
    assert df.Susceptibles.min() == N


@pytest.mark.parametrize("incubacao", [2, 20])
def test_e09_a_incubacao_dura_incubation_period_passos(incubacao):  # T9
    df, _ = rodar(1, 1, N=1, first_infection_time=0, incubation_period=incubacao, recover_period=1000)
    assert int((df.Exposed == 1).sum()) == incubacao


def test_e09b_a_fase_infecciosa_dura_recover_period_passos():  # T9, segundo parametro de duracao
    df, _ = rodar(1, 1, pontos=200, N=1, first_infection_time=0, incubation_period=20, recover_period=100)
    print("coletas como exposto:", int((df.Exposed == 1).sum()), "coletas como infectado:", int((df.Infected == 1).sum()))
    assert int((df.Infected == 1).sum()) == 100


def test_e10_o_primeiro_caso_surge_em_first_infection_time():
    df, _ = rodar(1, 1, first_infection_time=10)
    primeiro = int((df.Susceptibles < N).idxmax())
    print("primeira coleta com um caso:", primeiro)
    assert primeiro in (10, 11)
