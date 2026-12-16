"""Executa todas as medidas de verificacao em UMA variante do codigo do EclesiaSim.

Uso: python 10_executar_variante.py --codigo <pasta com agentes.py, modelo.py, calibracao_ga.py> --rotulo O --saida <pasta>

Cada variante roda em um processo proprio, porque os modulos se chamam sempre `modelo` e `agentes`.
Nada aqui altera o codigo da variante. As medidas sao:
  1. varreduras de agentes por chamada de step() e contador model.steps
  2. execucao base: sementes 1 a 30, 121 pontos, gerador global fixado com a mesma semente (protocolo dos experimentos anteriores)
  3. repetibilidade: semente do modelo 1 a 30, cada uma com 10 estados diferentes do gerador global (1001 a 1010)
  4. ruido da aptidao: avaliar_fitness() do repositorio, mesmo individuo, 30 estados do gerador global (2001 a 2030)
  5. testes de verificacao (invariantes, testes degenerados e de condicao extrema)
  6. rastreamento (traces): duracao observada do entusiasmo dos convertidos e transicoes observadas entre coletas
"""
import argparse, hashlib, json, os, random, sys, time
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--codigo", required=True)
ap.add_argument("--rotulo", required=True)
ap.add_argument("--saida", required=True)
a = ap.parse_args()
sys.path.insert(0, a.codigo)
import agentes  # noqa: E402
import modelo as mod  # noqa: E402

os.makedirs(a.saida, exist_ok=True)
EST = ["NAO_CRENTE", "ENTUSIASTA", "DISCIPULO", "INATIVO"]
SEMENTES = range(1, 31)
t_ini = time.perf_counter()


def rodar(semente_modelo, semente_global, pontos=120, **params):
    """Coleta inicial e depois (pontos - 1) chamadas de step() com coleta, como em calibracao_ga.py."""
    if semente_global is not None:
        random.seed(semente_global)
        np.random.seed(semente_global)
    m = mod.EclesiaSimModel(seed=semente_modelo, **params)
    m.datacollector.collect(m)
    for _ in range(pontos - 1):
        m.step()
        m.datacollector.collect(m)
    df = m.datacollector.get_model_vars_dataframe().reset_index(drop=True)
    df["MEMBRESIA"] = df["ENTUSIASTA"] + df["DISCIPULO"]
    return df, m


def rodar_com_rastro(semente, pontos=120, **params):
    """Igual a rodar(), mas guarda o estado de cada agente em cada coleta."""
    random.seed(semente); np.random.seed(semente)
    m = mod.EclesiaSimModel(seed=semente, **params)
    rastro = [[ag.estado for ag in m.fiel_agents]]
    for _ in range(pontos - 1):
        m.step()
        rastro.append([ag.estado for ag in m.fiel_agents])
    return np.array(rastro), m


def indicadores(df):
    return {"pico": int(df.MEMBRESIA.max()), "t_pico": int(df.MEMBRESIA.idxmax()),
            "final": int(df.MEMBRESIA.iloc[-1]), "inativos_final": int(df.INATIVO.iloc[-1]),
            "nao_crentes_final": int(df.NAO_CRENTE.iloc[-1])}


out = {"rotulo": a.rotulo, "python": sys.version.split()[0]}

# 1. Varreduras por chamada de step()
cont = {"n": 0}
orig = agentes.FielAgent.step
def contado(self):
    cont["n"] += 1
    return orig(self)
agentes.FielAgent.step = contado
random.seed(1); np.random.seed(1)
m = mod.EclesiaSimModel(seed=1)
varr = []
for _ in range(5):
    antes = cont["n"]; m.step(); varr.append((cont["n"] - antes) / m.num_agentes)
agentes.FielAgent.step = orig
out["varreduras_5_primeiras_chamadas"] = varr
out["model.steps_apos_5_chamadas"] = int(m.steps)

# 2. Execucao base, 121 pontos (o ponto extra serve para conferir o deslocamento de um passo)
partes = []
for s in SEMENTES:
    df, _ = rodar(s, s, pontos=121)
    df = df[EST + ["MEMBRESIA"]].copy(); df.insert(0, "t", range(len(df))); df.insert(0, "semente", s)
    partes.append(df)
pd.concat(partes, ignore_index=True).to_csv(os.path.join(a.saida, f"base_{a.rotulo}.csv"), index=False)

# 3. Repetibilidade com a semente do modelo fixa e o gerador global variando
linhas = []
for s in SEMENTES:
    for g in range(1001, 1011):
        df, _ = rodar(s, g)
        h = hashlib.sha256(df[EST].to_numpy().tobytes()).hexdigest()[:16]
        linhas.append({"semente_modelo": s, "estado_global": g, "hash_serie": h, **indicadores(df)})
pd.DataFrame(linhas).to_csv(os.path.join(a.saida, f"repetibilidade_{a.rotulo}.csv"), index=False)

# 4. Ruido da aptidao do repositorio para um mesmo individuo (parametros padrao, alvo linear do repositorio)
import calibracao_ga as cg  # noqa: E402
fit = []
for g in range(2001, 2031):
    random.seed(g); np.random.seed(g)
    fit.append(float(cg.avaliar_fitness([0.05, 12, 3, 0.05, 0.01])[0]))
pd.DataFrame({"estado_global": range(2001, 2031), "aptidao_rmse": fit}).to_csv(
    os.path.join(a.saida, f"aptidao_{a.rotulo}.csv"), index=False)

# 5. Testes de verificacao
testes = {}
def registrar(nome, passou, detalhe):
    testes[nome] = {"passou": bool(passou), "detalhe": detalhe}

df, m = rodar(1, 1)
tot = df[EST].sum(axis=1)
registrar("T1_conservacao_da_populacao", (tot == m.num_agentes).all(), f"soma minima {int(tot.min())}, maxima {int(tot.max())}")
registrar("T2_uma_varredura_por_chamada_de_step", all(v == 1.0 for v in varr), f"varreduras nas 5 primeiras chamadas: {varr}")
registrar("T3_contador_de_passos_igual_ao_numero_de_chamadas", out["model.steps_apos_5_chamadas"] == 5,
          f"model.steps = {out['model.steps_apos_5_chamadas']} apos 5 chamadas")
d1, _ = rodar(1, 111); d2, _ = rodar(1, 222)
registrar("T4_semente_do_modelo_repete_a_execucao", d1[EST].equals(d2[EST]),
          f"pontos diferentes na serie de discipulos: {int((d1.DISCIPULO != d2.DISCIPULO).sum())} de {len(d1)}")
rastro, _ = rodar_com_rastro(1)
proib = {("INATIVO", "NAO_CRENTE"), ("INATIVO", "ENTUSIASTA"), ("INATIVO", "DISCIPULO"), ("DISCIPULO", "ENTUSIASTA"),
         ("DISCIPULO", "NAO_CRENTE"), ("ENTUSIASTA", "NAO_CRENTE")}
obs = {}
for t in range(1, len(rastro)):
    mud = rastro[t] != rastro[t - 1]
    for de, para in zip(rastro[t - 1][mud], rastro[t][mud]):
        obs[(str(de), str(para))] = obs.get((str(de), str(para)), 0) + 1
registrar("T5_nenhuma_transicao_proibida", not (set(obs) & proib), {f"{k[0]}->{k[1]}": v for k, v in sorted(obs.items())})
df, _ = rodar(1, 1, beta=0.0)
registrar("T6_degenerado_beta_zero_sem_conversao", df.NAO_CRENTE.nunique() == 1, f"nao crentes: de {int(df.NAO_CRENTE.iloc[0])} a {int(df.NAO_CRENTE.iloc[-1])}")
df, _ = rodar(1, 1, p_saida=0.0)
registrar("T7_extremo_p_saida_zero_sem_inativos", int(df.INATIVO.max()) == 0, f"maximo de inativos: {int(df.INATIVO.max())}")
df, _ = rodar(1, 1, proporcao_inicial=0.0)
registrar("T8_extremo_sem_entusiastas_iniciais_nada_muda", int(df.NAO_CRENTE.min()) == m.num_agentes, f"minimo de nao crentes: {int(df.NAO_CRENTE.min())}")
TAU = 12
df, _ = rodar(1, 1, beta=0.0, p_saida=0.0, proporcao_inicial=0.2, tau=TAU)
primeiro_zero = int((df.ENTUSIASTA == 0).idxmax())
registrar("T9_entusiasmo_inicial_dura_tau_chamadas", primeiro_zero == TAU,
          f"tau = {TAU}. Os entusiastas iniciais viram discipulos na coleta {primeiro_zero}")
df, _ = rodar(1, 1, topologia_rede="estrela")
registrar("T10_rede_estrela_executa_e_conserva", (df[EST].sum(axis=1) == 1000).all(), "soma dos estados igual a 1000 em todas as coletas")
out["testes"] = testes
out["testes_aprovados"] = sum(t["passou"] for t in testes.values())
out["testes_total"] = len(testes)

# 6. Rastreamento: duracao observada do entusiasmo dos convertidos, sem saida (p_saida = 0), tau = 12
dur = {}
nc_inativo = 0
transicoes_total = 0
for s in SEMENTES:
    rastro, _ = rodar_com_rastro(s, p_saida=0.0)
    e = rastro == "ENTUSIASTA"
    for j in range(rastro.shape[1]):
        if rastro[0, j] != "NAO_CRENTE" or rastro[-1, j] != "DISCIPULO":
            continue  # so convertidos durante a execucao que chegaram a discipulo
        n = int(e[:, j].sum())
        dur[n] = dur.get(n, 0) + 1
    # com os parametros padrao: transicoes NAO_CRENTE -> INATIVO observadas entre duas coletas
    rastro2, _ = rodar_com_rastro(s)
    for t in range(1, len(rastro2)):
        mud = rastro2[t] != rastro2[t - 1]
        transicoes_total += int(mud.sum())
        nc_inativo += int(((rastro2[t - 1] == "NAO_CRENTE") & (rastro2[t] == "INATIVO")).sum())
out["rastro_duracao_entusiasmo_convertidos_(coletas: agentes)"] = {str(k): v for k, v in sorted(dur.items())}
out["rastro_transicoes_nao_crente_para_inativo_entre_coletas"] = nc_inativo
out["rastro_transicoes_observadas_total"] = transicoes_total

out["tempo_total_s"] = round(time.perf_counter() - t_ini, 1)
json.dump(out, open(os.path.join(a.saida, f"variante_{a.rotulo}.json"), "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
