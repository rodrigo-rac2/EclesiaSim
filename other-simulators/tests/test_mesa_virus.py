"""Testes de propriedades do exemplo virus_on_network do Mesa.

Correspondencia com os dez testes do EclesiaSim (T1 a T10) indicada em cada teste.
Nao ha parametro de duracao neste modelo, de modo que T9 nao se aplica.
V11 foi escrito a partir do historico do repositorio de origem (adendo, item 7).
"""
import random

import numpy as np

from adaptadores import mesa_virus as ad

State = ad.agentes_mod.State


def rodar(seed_modelo, estado_global, pontos=120, **params):
    random.seed(estado_global)
    np.random.seed(estado_global)
    return ad.simular(params, seed_modelo, pontos=pontos, devolver_modelo=True)


def test_v01_soma_dos_estados_igual_a_populacao():  # T1
    df, m = rodar(1, 1)
    assert (df[ad.ESTADOS].sum(axis=1) == ad.NUM_NODES).all()


def test_v02_cada_chamada_de_step_percorre_os_agentes_uma_vez(monkeypatch):  # T2
    chamadas = {"n": 0}
    original = ad.agentes_mod.VirusAgent.step

    def contado(self):
        chamadas["n"] += 1
        return original(self)

    monkeypatch.setattr(ad.agentes_mod.VirusAgent, "step", contado)
    m = ad.construir({}, 1)
    for _ in range(5):
        antes = chamadas["n"]
        m.step()
        assert chamadas["n"] - antes == ad.NUM_NODES


def test_v03_contador_de_passos_e_coletas_iguais_ao_numero_de_chamadas():  # T3
    m = ad.construir({}, 1)
    for _ in range(5):
        m.step()
    # Mesa 3 conta as chamadas em model.steps, e o ramo principal (Mesa 4) em model.time
    contador = m.steps if hasattr(m, "steps") else m.time
    assert contador == 5
    assert len(m.datacollector.get_model_vars_dataframe()) == 6


def test_v04_seed_do_modelo_repete_a_execucao_com_outro_estado_global():  # T4
    for s in range(1, 11):
        d1, _ = rodar(s, 111)
        d2, _ = rodar(s, 222)
        assert d1[ad.ESTADOS].equals(d2[ad.ESTADOS]), f"seed {s}"


def test_v04b_mesma_seed_e_mesmo_estado_global_repetem_e_seeds_diferentes_diferem():
    d1, _ = rodar(1, 111)
    d2, _ = rodar(1, 111)
    assert d1[ad.ESTADOS].equals(d2[ad.ESTADOS])
    series = {tuple(rodar(s, 111)[0][ad.SERIE]) for s in range(1, 11)}
    assert len(series) > 1


def test_v05_nenhuma_transicao_proibida():  # T5: o resistente e imune e nao muda
    proibidas = {(State.RESISTANT, State.SUSCEPTIBLE), (State.RESISTANT, State.INFECTED)}
    observadas = set()
    for s in range(1, 21):
        m = ad.construir({}, s)
        anterior = {a.unique_id: a.state for a in m.agents}
        for _ in range(119):
            m.step()
            atual = {a.unique_id: a.state for a in m.agents}
            observadas |= {(anterior[i], atual[i]) for i in atual if anterior[i] != atual[i]}
            anterior = atual
    assert not (observadas & proibidas)


def test_v06_degenerado_sem_transmissao_os_infectados_nao_aumentam():  # T6
    for s in range(1, 11):
        df, _ = rodar(s, 1, virus_spread_chance=0.0, initial_outbreak_size=3)
        assert (df.Infected.diff().dropna() <= 0).all()


def test_v07_extremo_sem_recuperacao_nao_ha_resistentes_nem_queda_de_infectados():  # T7
    for s in range(1, 11):
        df, _ = rodar(s, 1, recovery_chance=0.0)
        assert df.Resistant.max() == 0
        assert (df.Infected.diff().dropna() >= 0).all()


def test_v08_extremo_sem_surto_inicial_nada_muda():  # T8
    df, _ = rodar(1, 1, initial_outbreak_size=0)
    assert df.Susceptible.min() == ad.NUM_NODES


def test_v09_extremo_sem_ganho_de_resistencia_nao_ha_resistentes():
    for s in range(1, 11):
        df, _ = rodar(s, 1, gain_resistance_chance=0.0)
        assert df.Resistant.max() == 0


def test_v10_surto_inicial_tem_o_tamanho_pedido():
    for k in [1, 3, 5]:
        df, _ = rodar(1, 1, initial_outbreak_size=k)
        assert df.Infected.iloc[0] == k


def test_v11_grau_medio_da_rede_igual_ao_parametro():
    # escrito a partir do historico do repositorio de origem (adendo, item 7)
    n, graus = 2000, []
    for s in range(n):
        m = ad.construir({}, s)
        graus.append(np.mean([len(list(c.neighborhood)) for c in m.grid.all_cells]))
    media, ep = np.mean(graus), np.std(graus, ddof=1) / np.sqrt(n)
    print(f"grau medio {media:.4f} erro padrao {ep:.4f}")
    assert abs(media - 3) <= 4 * ep
