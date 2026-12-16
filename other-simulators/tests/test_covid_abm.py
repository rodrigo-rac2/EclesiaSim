"""Testes de propriedades do COVID-Agent-Based-Model (Bailey) com mesa_SIR 0.0.3.

Correspondencia com os dez testes do EclesiaSim (T1 a T10) indicada em cada teste.
Os testes usam a subclasse ComSeed do adaptador e fixam os geradores globais, porque
o simulador sorteia com os geradores globais random e numpy.
"""
import random

import numpy as np

from adaptadores import covid_abm as ad

POP = ad.PADRAO["population"]


def rodar(seed_modelo, estado_global, pontos=ad.PONTOS, com_seed=True, **params):
    random.seed(estado_global)
    np.random.seed(estado_global)
    return ad.simular(params, seed_modelo, pontos=pontos, devolver_modelo=True, com_seed=com_seed)


def test_c01_soma_dos_estados_igual_a_populacao():  # T1
    df, m = rodar(1, 1)
    assert (df[ad.ESTADOS].sum(axis=1) == POP).all()


def test_c01b_soma_dos_estados_igual_a_populacao_com_reinfeccao():  # T1, com reinfection_rate > 0
    df, m = rodar(1, 1, reinfection_rate=0.5)
    assert (df[ad.ESTADOS].sum(axis=1) == POP).all()


def test_c02_cada_chamada_de_step_percorre_os_agentes_vivos_uma_vez(monkeypatch):  # T2
    chamadas = {"n": 0}
    original = ad.agentes_mod.human.step

    def contado(self):
        chamadas["n"] += 1
        return original(self)

    monkeypatch.setattr(ad.agentes_mod.human, "step", contado)
    random.seed(1); np.random.seed(1)
    m = ad.construir({}, 1)
    for _ in range(10):
        vivos = m.schedule.get_agent_count()
        antes = chamadas["n"]
        m.step()
        assert chamadas["n"] - antes == vivos


def test_c03_contador_de_passos_e_coletas_iguais_ao_numero_de_chamadas():  # T3
    random.seed(1); np.random.seed(1)
    m = ad.construir({}, 1)
    for _ in range(5):
        m.step()
    assert m.schedule.steps == 5
    assert len(m.datacollector.get_model_vars_dataframe()) == 6


def test_c04_seed_do_modelo_repete_a_execucao_com_outro_estado_global():  # T4
    d1, _ = rodar(1, 111)
    d2, _ = rodar(1, 222)
    assert d1[ad.ESTADOS].equals(d2[ad.ESTADOS])


def test_c04b_mesma_seed_e_mesmo_estado_global_repetem():
    d1, _ = rodar(1, 111)
    d2, _ = rodar(1, 111)
    assert d1[ad.ESTADOS].equals(d2[ad.ESTADOS])


def test_c04c_sem_a_subclasse_o_estado_global_repete_a_execucao():
    # uso documentado: COVID_model() sem argumentos, com os geradores globais fixados
    d1, _ = rodar(None, 111, com_seed=False)
    d2, _ = rodar(None, 111, com_seed=False)
    assert d1[ad.ESTADOS].equals(d2[ad.ESTADOS])


def test_c05_nenhuma_transicao_proibida():  # T5: morto nao volta, e recuperado nao se infecta com reinfection_rate = 0
    random.seed(1); np.random.seed(1)
    m = ad.construir({}, 1)
    todos = list(m.schedule.agents)
    foi_recuperado = set()
    vivos_antes = m.schedule.get_agent_count()
    for _ in range(90):
        m.step()
        assert m.schedule.get_agent_count() <= vivos_antes
        vivos_antes = m.schedule.get_agent_count()
        for a in todos:
            if a.unique_id in foi_recuperado:
                assert not a.infected
            if a.recovered:
                foi_recuperado.add(a.unique_id)


def test_c06_degenerado_sem_transmissao_os_suscetiveis_nao_mudam():  # T6
    df, _ = rodar(1, 1, ptrans=0.0)
    assert df.susceptible.nunique() == 1


def test_c07_extremo_sem_letalidade_nao_ha_mortos():  # T7
    df, _ = rodar(1, 1, death_rate=0.0)
    assert df.dead.max() == 0


def test_c08_extremo_sem_infectados_iniciais_nada_muda():  # T8
    df, _ = rodar(1, 1, I0=0.0)
    assert df.susceptible.min() == POP


def test_c09_infeccao_inicial_dura_recovery_days_passos():  # T9
    dias = 21
    df, _ = rodar(1, 1, ptrans=0.0, death_rate=0.0, I0=0.2, recovery_days=dias, recovery_sd=0)
    assert int((df.infected == 0).idxmax()) == dias


def test_c10_proporcao_de_mortos_igual_a_death_rate():
    # README: death_rate = probabilidade de morrer depois de infectado, entre progression_period e recovery_days
    taxa = ad.PADRAO["death_rate"]
    df, _ = rodar(1, 1, ptrans=0.0, I0=1.0, severe=1.0)
    mortos = df.dead.iloc[-1] / POP
    ep = (taxa * (1 - taxa) / POP) ** 0.5
    print(f"proporcao de mortos {mortos:.4f}, documentada {taxa}, erro padrao {ep:.4f}")
    assert abs(mortos - taxa) <= 4 * ep


def test_c11_proporcao_inicial_de_infectados_igual_a_I0():
    i0 = 0.1
    df, _ = rodar(1, 1, I0=i0)
    ep = (i0 * (1 - i0) / POP) ** 0.5
    assert abs(df.infected.iloc[0] / POP - i0) <= 4 * ep
