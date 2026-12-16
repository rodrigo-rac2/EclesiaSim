"""Piso de ruido da recuperacao de parametros: RMSE de simulacoes feitas com os parametros
verdadeiros (padrao) contra o alvo sintetico (media das 30 sementes do experimento 1).
Usa sementes 101 a 130, as mesmas da reavaliacao dos melhores individuos do GA,
e tambem a aptidao exata do GA (3 repeticoes, semente global 42) para os parametros verdadeiros."""
import argparse, json, random, sys
import numpy as np, pandas as pd
ap = argparse.ArgumentParser(); ap.add_argument("--codigo", required=True); ap.add_argument("--resumo-base", required=True); ap.add_argument("--saida", required=True)
a = ap.parse_args()
sys.path.insert(0, a.codigo)
import calibracao_ga as cg
from common import importar_modelo, rodar
mod = importar_modelo(a.codigo)
alvo = pd.read_csv(a.resumo_base)["MEMBRESIA_mean"].values
rm = [float(np.sqrt(np.mean((rodar(mod, s)[0]["MEMBRESIA"].values - alvo) ** 2))) for s in range(101, 131)]
cg.SERIE_ALVO = alvo
random.seed(42); np.random.seed(42)
fit = cg.avaliar_fitness([0.05, 12, 3, 0.05, 0.01])[0]
out = {"rmse_parametros_verdadeiros_media_30": float(np.mean(rm)), "rmse_parametros_verdadeiros_dp_30": float(np.std(rm, ddof=1)),
       "aptidao_ga_parametros_verdadeiros": float(fit)}
json.dump(out, open(a.saida, "w"), indent=2); print(out)
