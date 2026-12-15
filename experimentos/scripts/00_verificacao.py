"""Verificacao basica: o modelo roda, quantas varreduras de agentes cada step() faz,
conservacao da populacao, reprodutibilidade e tempo de uma simulacao."""
import argparse, json, platform, random, sys, time
from importlib.metadata import version
import numpy as np
from common import importar_modelo, rodar

ap = argparse.ArgumentParser()
ap.add_argument("--codigo", required=True)
ap.add_argument("--saida", required=True)
a = ap.parse_args()
mod = importar_modelo(a.codigo)

out = {"python": sys.version.split()[0], "plataforma": platform.platform(), "processador": platform.processor(),
       "versoes": {p: version(p) for p in ["mesa", "deap", "pandas", "numpy", "networkx", "matplotlib"]}}

# 1. Quantas varreduras de agentes por chamada de model.step()
import agentes
cont = {"n": 0}
orig = agentes.FielAgent.step
def contado(self):
    cont["n"] += 1
    return orig(self)
agentes.FielAgent.step = contado
random.seed(1); np.random.seed(1)
m = mod.EclesiaSimModel(seed=1)
varr = []
for i in range(5):
    antes = cont["n"]; m.step(); varr.append((cont["n"] - antes) / m.num_agentes)
agentes.FielAgent.step = orig
out["varreduras_por_chamada_step_(5_primeiras)"] = varr
out["model.steps_apos_5_chamadas"] = m.steps
out["simulator.time_apos_5_chamadas"] = m.schedule.time

# 2. Conservacao e grau da rede
df, m = rodar(mod, 1)
tot = df[["NAO_CRENTE", "ENTUSIASTA", "DISCIPULO", "INATIVO"]].sum(axis=1)
out["conservacao_populacao"] = bool((tot == 1000).all())
out["linhas_da_serie"] = len(df)
graus = [d for _, d in m.G.degree()]
out["rede_padrao"] = {"grau_medio": float(np.mean(graus)), "grau_min": min(graus), "grau_max": max(graus),
                      "fracao_grau<=3": float(np.mean(np.array(graus) <= 3))}

# 3. Reprodutibilidade
df2, _ = rodar(mod, 1)
out["mesma_semente_global_e_do_modelo_reproduz"] = bool(df.equals(df2))
random.seed(999); np.random.seed(999)
m3 = mod.EclesiaSimModel(seed=1); m3.datacollector.collect(m3)
for _ in range(119):
    m3.step(); m3.datacollector.collect(m3)
df3 = m3.datacollector.get_model_vars_dataframe()
out["so_semente_do_modelo_reproduz"] = bool((df3["DISCIPULO"].values == df["DISCIPULO"].values).all())

# 4. Tempo
t = time.perf_counter()
for s in range(5):
    rodar(mod, 100 + s)
out["tempo_medio_por_simulacao_s"] = (time.perf_counter() - t) / 5

json.dump(out, open(a.saida, "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
