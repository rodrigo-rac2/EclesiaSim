"""Experimento 2: analise de sensibilidade um parametro por vez (OAT).

Cada parametro varia sozinho e os demais ficam no valor padrao do construtor.
10 sementes por configuracao. Indicadores: pico, passo do pico e valores finais.
"""
import argparse, os, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from common import importar_modelo, rodar

PADRAO = {"beta": 0.05, "tau": 12, "delta": 3, "p_saida": 0.01, "proporcao_inicial": 0.05,
          "probabilidade_p": 0.1, "topologia_rede": "pequeno-mundo"}
GRADE = {
    "beta": [0.01, 0.025, 0.05, 0.10, 0.20],
    "tau": [3, 6, 12, 24, 48],
    "delta": [1, 2, 3, 4, 6],
    "p_saida": [0.0, 0.005, 0.01, 0.02, 0.05],
    "proporcao_inicial": [0.01, 0.05, 0.10, 0.25],
    "probabilidade_p": [0.0, 0.1, 0.5, 1.0],
    "topologia_rede": ["pequeno-mundo", "estrela"],
}
ap = argparse.ArgumentParser()
ap.add_argument("--codigo", required=True)
ap.add_argument("--saida", required=True)
ap.add_argument("--sementes", type=int, default=10)
a = ap.parse_args()
mod = importar_modelo(a.codigo)
os.makedirs(a.saida, exist_ok=True)

t0 = time.perf_counter()
linhas = []
for par, valores in GRADE.items():
    for v in valores:
        for s in range(1, a.sementes + 1):
            df, _ = rodar(mod, s, **{par: v})
            df = df.reset_index(drop=True)
            linhas.append({"parametro": par, "valor": v, "semente": s,
                           "membresia_pico": int(df.MEMBRESIA.max()), "t_pico": int(df.MEMBRESIA.idxmax()),
                           "membresia_final": int(df.MEMBRESIA.iloc[-1]), "inativos_final": int(df.INATIVO.iloc[-1]),
                           "nao_crentes_final": int(df.NAO_CRENTE.iloc[-1])})
bruto = pd.DataFrame(linhas)
bruto.to_csv(os.path.join(a.saida, "02_sensibilidade_bruto.csv"), index=False)
IND = ["membresia_pico", "t_pico", "membresia_final", "inativos_final", "nao_crentes_final"]
res = bruto.groupby(["parametro", "valor"], sort=False)[IND].agg(["mean", "std"])
res.columns = [f"{c}_{k}" for c, k in res.columns]
res = res.round(2).reset_index()
res.to_csv(os.path.join(a.saida, "02_sensibilidade_resumo.csv"), index=False)
print(res.to_string())

nomes = {"beta": "beta (conversão por contato)", "tau": "tau (duração do entusiasmo)", "delta": "delta (limiar de isolamento)",
         "p_saida": "p_saida (saída por passo)", "proporcao_inicial": "proporção inicial de entusiastas",
         "probabilidade_p": "p de religação (Watts-Strogatz)"}
fig, axs = plt.subplots(2, 3, figsize=(12, 6.5))
for ax, par in zip(axs.ravel(), nomes):
    r = res[res.parametro == par]
    x = range(len(r))
    for col, cor, rot in [("membresia_pico", "#d95f02", "Membresia no pico"), ("membresia_final", "#1b9e77", "Membresia final (t=119)"),
                          ("inativos_final", "#7570b3", "Inativos finais"), ("nao_crentes_final", "#7f7f7f", "Não crentes finais")]:
        ax.errorbar(x, r[col + "_mean"], yerr=r[col + "_std"], marker="o", ms=4, capsize=3, color=cor, label=rot, lw=1.3)
    ax.set_xticks(list(x)); ax.set_xticklabels([str(v) for v in r.valor]); ax.set_xlabel(nomes[par]); ax.grid(alpha=0.3)
    ax.axvline(list(r.valor).index(PADRAO[par]), color="k", ls=":", lw=0.8)
axs[0, 0].set_ylabel("Agentes"); axs[1, 0].set_ylabel("Agentes"); axs[0, 0].legend(fontsize=7, frameon=False)
fig.suptitle(f"Sensibilidade um parâmetro por vez, {a.sementes} sementes por ponto (linha pontilhada: valor padrão)")
fig.tight_layout(); fig.savefig(os.path.join(a.saida, "02_sensibilidade.png"), dpi=160)
print(f"tempo total: {time.perf_counter() - t0:.1f} s")
