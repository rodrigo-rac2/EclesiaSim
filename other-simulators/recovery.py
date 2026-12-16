"""Recuperacao de parametros conhecidos, com o procedimento do artigo (Secoes 3.2 e 4.4).

Uso: python recuperacao.py --sim <adaptador> --saida <pasta> [--processos 4]
Etapas: alvo (media de 30 simulacoes, seeds 1 a 30, parametros verdadeiros), tres rodadas
do algoritmo genetico (seeds 1, 2 e 3), reavaliacao com 30 novas seeds (101 a 130).
"""
import argparse
import importlib
import json
import multiprocessing as mp
import os
import random
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adaptadores.base import parar  # noqa: E402
from comum import ga_comum as gc  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--sim", required=True)
ap.add_argument("--saida", required=True)
ap.add_argument("--processos", type=int, default=4)
ap.add_argument("--sementes-ga", type=int, nargs="+", default=[1, 2, 3])
a = ap.parse_args()
ad = importlib.import_module(f"adaptadores.{a.sim}")
VERD = {n: v for n, v, *_ in ad.PARAMS}
NOMES = list(VERD)


def serie(args):
    params, s = args
    return gc.rodar(ad, params, s)[ad.SERIE].values.astype(float)


CAL = None


def avaliar_global(ind):
    return CAL.avaliar(ind)


def rmse(x, alvo):
    return float(np.sqrt(np.mean((x - alvo) ** 2)))


if __name__ == "__main__":
    if parar():
        sys.exit("PARAR encontrado")
    os.makedirs(a.saida, exist_ok=True)
    pool0 = mp.get_context("fork").Pool(a.processos)
    alvo = np.mean(pool0.map(serie, [(VERD, s) for s in range(1, 31)]), axis=0)
    cal = gc.Calibracao(ad, alvo)
    CAL = cal
    cal.toolbox.register("evaluate", avaliar_global)
    ind_verd = [VERD[n] for n in NOMES]
    apt_verd = cal.avaliar(ind_verd)[0]
    # aptidao da mesma solucao, 30 vezes: com os geradores globais fixados (procedimento) e sem fixar
    rep_fix = [cal.avaliar(ind_verd)[0] for _ in range(30)]
    rep_livre = []
    for i in range(30):
        random.seed(1000 + i); np.random.seed(1000 + i)
        rep_livre.append(cal.avaliar_sem_fixar(ind_verd)[0])
    rm_verd = [rmse(x, alvo) for x in pool0.map(serie, [(VERD, s) for s in range(101, 131)])]
    pool0.close()

    pool = mp.get_context("fork").Pool(a.processos)  # criado depois do alvo, que os processos herdam
    n_aval = {"n": 0}

    def mapa(f, itens):
        itens = list(itens)
        n_aval["n"] += len(itens)
        return pool.map(f, itens)

    cal.toolbox.register("map", mapa)
    logs, melhores = [], []
    for sga in a.sementes_ga:
        if parar():
            sys.exit("PARAR encontrado")
        random.seed(sga); np.random.seed(sga)
        n_aval["n"] = 0
        t0 = time.perf_counter()
        melhor, log = cal.main_ga()
        dt = time.perf_counter() - t0
        for reg in log:
            logs.append({"sim": ad.NOME, "semente_ga": sga, "geracao": reg["gen"], "rmse_min": reg["min"], "rmse_medio": reg["avg"]})
        d = gc.decodificar(melhor, ad)
        fora = sum(1 for i, (_n, _v, lo, hi, _i) in enumerate(ad.PARAMS) if not (lo <= melhor[i] <= hi))
        rm = [rmse(x, alvo) for x in pool.map(serie, [(d, s) for s in range(101, 131)])]
        linha = {"sim": ad.NOME, "semente_ga": sga, "aptidao": melhor.fitness.values[0], **d,
                 "genes_fora_dos_limites": fora, "avaliacoes": n_aval["n"], "tempo_s": round(dt, 1),
                 "rmse_30_media": float(np.mean(rm)), "rmse_30_dp": float(np.std(rm, ddof=1))}
        for n in NOMES:
            v = VERD[n]
            linha[f"recuperado_{n}"] = bool(abs(d[n] - v) <= 0.2 * abs(v)) if v != 0 else bool(d[n] == 0)
        linha["recuperados"] = sum(linha[f"recuperado_{n}"] for n in NOMES)
        melhores.append(linha)
        print(json.dumps(linha), flush=True)
    pool.close()

    pd.DataFrame(logs).to_csv(os.path.join(a.saida, f"recuperacao_{ad.NOME}_convergencia.csv"), index=False)
    mel = pd.DataFrame(melhores)
    mel.to_csv(os.path.join(a.saida, f"recuperacao_{ad.NOME}_melhores.csv"), index=False)
    pd.DataFrame({"t": range(len(alvo)), "alvo": alvo}).to_csv(os.path.join(a.saida, f"recuperacao_{ad.NOME}_alvo.csv"), index=False)
    lg = pd.DataFrame(logs)
    dp_verd = float(np.std(rm_verd, ddof=1))
    resumo = {
        "sim": ad.NOME, "serie": ad.SERIE, "pontos": int(len(alvo)), "parametros_verdadeiros": VERD,
        "limites": {n: [lo, hi] for n, _v, lo, hi, _i in ad.PARAMS},
        "aptidao_parametros_verdadeiros": float(apt_verd),
        "aptidao_verdadeiros_30x_globais_fixados_valores_distintos": len(set(rep_fix)),
        "aptidao_verdadeiros_30x_globais_fixados_min_max": [float(min(rep_fix)), float(max(rep_fix))],
        "aptidao_verdadeiros_30x_globais_livres_valores_distintos": len(set(rep_livre)),
        "aptidao_verdadeiros_30x_globais_livres_min_max": [float(min(rep_livre)), float(max(rep_livre))],
        "rmse_30_verdadeiros_media": float(np.mean(rm_verd)), "rmse_30_verdadeiros_dp": dp_verd,
        "erro_padrao_media_de_3": dp_verd / 3 ** 0.5,
        "aptidao_min_geracao_0": [float(x) for x in lg[lg.geracao == 0].rmse_min],
        "aptidao_min_geracao_10": [float(x) for x in lg[lg.geracao == 10].rmse_min],
        "aptidao_melhor_por_rodada": [float(x) for x in mel.aptidao],
        "rmse_30_solucoes_media": [float(x) for x in mel.rmse_30_media],
        "diferenca_rmse_verdadeiros_menos_solucoes": [float(np.mean(rm_verd) - x) for x in mel.rmse_30_media],
        "parametros_recuperados_por_rodada": [int(x) for x in mel.recuperados],
        "total_de_parametros": len(NOMES),
        "recuperou_todos_nas_tres_rodadas": bool((mel.recuperados == len(NOMES)).all()),
    }
    json.dump(resumo, open(os.path.join(a.saida, f"recuperacao_{ad.NOME}_resumo.json"), "w"), indent=2)
    print(json.dumps(resumo, indent=2))
