"""Efeito medido dos achados sobre a saida, com seeds de 1 a 30 e parametros padrao.

Uso: python efeitos.py --sim abm_epidemic|covid_abm --saida <pasta>
abm_epidemic: executar duas vezes, a segunda com ABM_EPIDEMIC_REPO apontando para a copia corrigida.
"""
import argparse
import importlib
import json
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--sim", required=True)
ap.add_argument("--saida", required=True)
a = ap.parse_args()
from adaptadores.base import parar  # noqa: E402

ad = importlib.import_module(f"adaptadores.{a.sim}")


def rodar(s, **p):
    # o sinalizador interrompe antes de cada simulacao, sem gravar resultados parciais
    if parar():
        sys.exit("PARAR encontrado")
    random.seed(s); np.random.seed(s)
    return ad.simular(p, s)


def ms(v):
    return {"media": float(np.mean(v)), "dp": float(np.std(v, ddof=1)), "min": float(np.min(v)), "max": float(np.max(v))}


def passo_do_evento(ocorre):
    """Primeiro passo em que a condicao vale, ou None quando ela nao vale em nenhum passo."""
    return int(ocorre.idxmax()) if ocorre.any() else None


def ms_do_evento(passos):
    """Estatisticas so das execucoes em que o evento ocorreu; null quando nao ha o que calcular."""
    v = [p for p in passos if p is not None]
    r = {"execucoes": len(passos), "execucoes_em_que_ocorreu": len(v)}
    r.update({"media": float(np.mean(v)) if v else None, "dp": float(np.std(v, ddof=1)) if len(v) > 1 else None,
              "min": float(np.min(v)) if v else None, "max": float(np.max(v)) if v else None})
    return r


out = {"sim": ad.NOME}
if a.sim == "abm_epidemic":
    dfs = [rodar(s) for s in range(1, 31)]
    out["casos_ao_final_(100_menos_suscetiveis)"] = ms([100 - d.Susceptibles.iloc[-1] for d in dfs])
    out["pico_de_infectados"] = ms([d.Infected.max() for d in dfs])
    out["passo_em_que_os_suscetiveis_chegam_a_zero"] = ms_do_evento([passo_do_evento(d.Susceptibles == 0) for d in dfs])
    out["infectados_no_passo_119"] = ms([d.Infected.iloc[-1] for d in dfs])
    for taxa in [0.0, 0.05, 0.5, 0.95, 1.0]:
        out[f"casos_ao_final_com_infection_rate_{taxa}"] = ms([100 - rodar(s, infection_rate=taxa).Susceptibles.iloc[-1] for s in range(1, 11)])
if a.sim == "covid_abm":
    dfs = [rodar(s) for s in range(1, 31)]
    pop = 1000
    out["mortos_ao_final_sobre_populacao"] = ms([d.dead.iloc[-1] / pop for d in dfs])
    out["mortos_ao_final_sobre_infectados_alguma_vez"] = ms([d.dead.iloc[-1] / (pop - d.susceptible.iloc[-1]) for d in dfs])
    out["death_rate_documentada"] = 0.0193
    out["severe_documentado"] = 0.18
    d1 = [rodar(s, ptrans=0.0, I0=1.0, severe=1.0) for s in range(1, 11)]
    out["mortos_sobre_infectados_com_todos_infectados_e_graves"] = ms([d.dead.iloc[-1] / pop for d in d1])
    d2 = [rodar(s, reinfection_rate=0.5) for s in range(1, 11)]
    out["maior_soma_dos_estados_com_reinfection_rate_0.5"] = ms([d[ad.ESTADOS].sum(axis=1).max() for d in d2])
    d3 = [rodar(s, reinfection_rate=0.05) for s in range(1, 11)]
    out["maior_soma_dos_estados_com_reinfection_rate_0.05"] = ms([d[ad.ESTADOS].sum(axis=1).max() for d in d3])
    d4 = [rodar(s, ptrans=0.0, death_rate=0.0, I0=0.2, recovery_days=21, recovery_sd=0) for s in range(1, 6)]
    out["primeira_coleta_sem_infectados_com_recovery_days_21_e_sd_0"] = ms_do_evento([passo_do_evento(d.infected == 0) for d in d4])
os.makedirs(a.saida, exist_ok=True)
json.dump(out, open(os.path.join(a.saida, f"efeitos_{ad.NOME}.json"), "w"), indent=2)
print(json.dumps(out, indent=2))
