"""Experimento 1: execucao base com os parametros padrao de EclesiaSimModel, 30 sementes."""
import argparse, os, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from common import importar_modelo, rodar

ESTADOS = ["NAO_CRENTE", "ENTUSIASTA", "DISCIPULO", "INATIVO", "MEMBRESIA"]
ap = argparse.ArgumentParser()
ap.add_argument("--codigo", required=True)
ap.add_argument("--saida", required=True)
ap.add_argument("--sementes", type=int, default=30)
a = ap.parse_args()
mod = importar_modelo(a.codigo)
os.makedirs(a.saida, exist_ok=True)

t0 = time.perf_counter()
partes = []
for s in range(1, a.sementes + 1):
    df, _ = rodar(mod, s)
    df = df[ESTADOS].reset_index(drop=True)
    df.insert(0, "t", range(len(df)))
    df.insert(0, "semente", s)
    partes.append(df)
bruto = pd.concat(partes, ignore_index=True)
bruto.to_csv(os.path.join(a.saida, "01_base_bruto.csv"), index=False)

res = bruto.groupby("t")[ESTADOS].agg(["mean", "std", "min", "max"])
res.columns = [f"{c}_{k}" for c, k in res.columns]
res.round(3).to_csv(os.path.join(a.saida, "01_base_resumo_por_passo.csv"))

# indicadores por semente
ind = []
for s, g in bruto.groupby("semente"):
    g = g.reset_index(drop=True)
    ind.append({"semente": s, "membresia_inicial": int(g.MEMBRESIA.iloc[0]), "membresia_pico": int(g.MEMBRESIA.max()),
                "t_pico": int(g.MEMBRESIA.idxmax()), "membresia_final": int(g.MEMBRESIA.iloc[-1]),
                "entusiastas_final": int(g.ENTUSIASTA.iloc[-1]), "discipulos_final": int(g.DISCIPULO.iloc[-1]),
                "inativos_final": int(g.INATIVO.iloc[-1]), "nao_crentes_final": int(g.NAO_CRENTE.iloc[-1])})
ind = pd.DataFrame(ind)
ind.to_csv(os.path.join(a.saida, "01_base_indicadores_por_semente.csv"), index=False)
desc = ind.drop(columns="semente").agg(["mean", "std", "min", "max"]).T.round(2)
desc.to_csv(os.path.join(a.saida, "01_base_indicadores_resumo.csv"))
print(desc)

fig, ax = plt.subplots(figsize=(7.5, 4.5))
cores = {"NAO_CRENTE": "#7f7f7f", "ENTUSIASTA": "#d95f02", "DISCIPULO": "#1b9e77", "INATIVO": "#7570b3", "MEMBRESIA": "#000000"}
rot = {"NAO_CRENTE": "Não crentes", "ENTUSIASTA": "Entusiastas", "DISCIPULO": "Discípulos", "INATIVO": "Inativos",
       "MEMBRESIA": "Membresia (entusiastas + discípulos)"}
for e in ESTADOS:
    m, d = res[f"{e}_mean"], res[f"{e}_std"]
    ax.plot(res.index, m, color=cores[e], label=rot[e], lw=2 if e == "MEMBRESIA" else 1.4, ls="--" if e == "MEMBRESIA" else "-")
    ax.fill_between(res.index, m - d, m + d, color=cores[e], alpha=0.15, lw=0)
ax.set_xlabel("Passo de simulação"); ax.set_ylabel("Número de agentes")
ax.set_title(f"EclesiaSim, parâmetros padrão: média e desvio padrão de {a.sementes} sementes")
ax.legend(fontsize=8, frameon=False); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(a.saida, "01_base.png"), dpi=160)
print(f"tempo total: {time.perf_counter() - t0:.1f} s")
