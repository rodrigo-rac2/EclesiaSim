"""Repetibilidade a partir de uma unica seed, com as quantidades da Secao 4.2 do artigo.

Uso: python repetibilidade.py --sim <adaptador> --saida <pasta>
Condicoes, com seeds do modelo de 1 a 30 e 10 execucoes por seed:
  A. seed do modelo fixa e geradores globais (random e numpy) em estados diferentes;
  B. seed do modelo fixa e geradores globais no mesmo estado;
  C. (simuladores sem argumento de seed) uso documentado, sem a subclasse, com os
     geradores globais no mesmo estado.
Para cada condicao: numero de series distintas entre as 300 execucoes (a seed nao entra na
comparacao, como em hash_serie.nunique() nos programas do artigo), amplitude do pico entre as
10 execucoes de uma mesma seed (media e maxima) e parcela da variancia do pico dentro da seed
(soma de quadrados dentro das seeds dividida pela soma de quadrados total, entre 0 e 1).
Ao final, numero de series distintas entre as 30 seeds, com os geradores globais recolocados
no mesmo estado antes de cada seed.
"""
import argparse
import importlib
import json
import os
import random
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adaptadores.base import parar  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--sim", required=True)
ap.add_argument("--saida", required=True)
a = ap.parse_args()
ad = importlib.import_module(f"adaptadores.{a.sim}")
SEEDS, EXEC = range(1, 31), 10


def condicao(nome, estado_global, **kw):
    linhas, series, por_seed_series = [], set(), {}
    for s in SEEDS:
        for r in range(EXEC):
            g = estado_global(s, r)
            random.seed(g); np.random.seed(g)
            df = ad.simular({}, s, **kw)
            x = df[ad.SERIE].values
            chave = tuple(map(tuple, df.values.tolist()))  # todas as series coletadas
            series.add(chave)
            por_seed_series.setdefault(s, set()).add(chave)
            linhas.append({"sim": ad.NOME, "condicao": nome, "seed": s, "execucao": r, "estado_global": g,
                           "pico": float(x.max()), "passo_do_pico": int(x.argmax()), "final": float(x[-1])})
    d = pd.DataFrame(linhas)
    por_seed = d.groupby("seed").pico
    amp = por_seed.max() - por_seed.min()
    sq_dentro = float(((d.pico - por_seed.transform("mean")) ** 2).sum())
    sq_total = float(((d.pico - d.pico.mean()) ** 2).sum())
    passo = d.groupby("seed").passo_do_pico
    amp_passo = passo.max() - passo.min()
    resumo = {"condicao": nome, "execucoes": len(d),
              "seeds_com_as_10_execucoes_identicas": int(sum(len(v) == 1 for v in por_seed_series.values())),
              "series_distintas": len(series),
              "amplitude_media_do_passo_do_pico": float(amp_passo.mean()), "amplitude_maxima_do_passo_do_pico": float(amp_passo.max()),
              "amplitude_media_do_pico": float(amp.mean()), "amplitude_maxima_do_pico": float(amp.max()),
              "pico_medio": float(d.pico.mean()),
              "parcela_da_variancia_dentro_da_seed": (sq_dentro / sq_total) if sq_total > 0 else None}
    return d, resumo


if __name__ == "__main__":
    if parar():
        sys.exit("PARAR encontrado")
    os.makedirs(a.saida, exist_ok=True)
    todas, resumos = [], []
    d, r = condicao("A: seed fixa, globais diferentes", lambda s, r: 100000 + 1000 * s + r); todas.append(d); resumos.append(r)
    d, r = condicao("B: seed fixa, globais iguais", lambda s, r: s); todas.append(d); resumos.append(r)
    if "com_seed" in ad.simular.__code__.co_varnames:
        d, r = condicao("C: sem seed no construtor, globais iguais", lambda s, r: s, com_seed=False); todas.append(d); resumos.append(r)
    # seeds diferentes dao series diferentes: os geradores globais voltam ao mesmo estado antes de
    # cada seed, para que so a seed do modelo mude entre as 30 execucoes
    vistas = set()
    for s in SEEDS:
        random.seed(1); np.random.seed(1)
        vistas.add(tuple(ad.simular({}, s)[ad.SERIE]))
    distintas = len(vistas)
    saida = {"sim": ad.NOME, "serie": ad.SERIE, "condicoes": resumos, "series_distintas_entre_30_seeds": distintas}
    pd.concat(todas).to_csv(os.path.join(a.saida, f"repetibilidade_{ad.NOME}.csv"), index=False)
    json.dump(saida, open(os.path.join(a.saida, f"repetibilidade_{ad.NOME}.json"), "w"), indent=2)
    print(json.dumps(saida, indent=2))
