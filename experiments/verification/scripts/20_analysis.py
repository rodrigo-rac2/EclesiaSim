"""Junta as saidas de 10_executar_variante.py e calcula as comparacoes entre variantes.

Uso: python 20_analise.py --resultados ../resultados
Variantes: O = original (commit 1d8fb91). P = passo unico. S = semente repassada a rede.
           PS = as duas correcoes. PSA = PS com ordem de ativacao sorteada a cada passo.
Nao executa o simulador. So le os CSV e JSON ja gravados.
"""
import argparse, json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser(); ap.add_argument("--resultados", required=True); a = ap.parse_args()
R = a.resultados
EST = ["NAO_CRENTE", "ENTUSIASTA", "DISCIPULO", "INATIVO"]
V = ["O", "P", "S", "PS", "PSA"]
base = {v: pd.read_csv(os.path.join(R, f"base_{v}.csv")) for v in V}
rep = {v: pd.read_csv(os.path.join(R, f"repetibilidade_{v}.csv")) for v in V}
apt = {v: pd.read_csv(os.path.join(R, f"aptidao_{v}.csv")) for v in V}
var = {v: json.load(open(os.path.join(R, f"variante_{v}.json"))) for v in V}
rng = np.random.default_rng(12345)
B = 10000
res = {}


def ind(df, pontos=120):
    """Indicadores por semente no protocolo de 120 pontos (t de 0 a 119)."""
    lin = []
    for s, g in df[df.t < pontos].groupby("semente"):
        g = g.reset_index(drop=True)
        lin.append({"semente": s, "pico": g.MEMBRESIA.max(), "t_pico": g.MEMBRESIA.idxmax(), "final": g.MEMBRESIA.iloc[-1],
                    "inativos_final": g.INATIVO.iloc[-1], "nao_crentes_final": g.NAO_CRENTE.iloc[-1]})
    return pd.DataFrame(lin).set_index("semente")


def ic_pareado(d):
    d = np.asarray(d, float)
    bs = rng.choice(d, size=(B, len(d)), replace=True).mean(axis=1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def ic_independente(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    bs = rng.choice(y, size=(B, len(y))).mean(axis=1) - rng.choice(x, size=(B, len(x))).mean(axis=1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


I = {v: ind(base[v]) for v in V}
INDS = ["pico", "t_pico", "final", "inativos_final", "nao_crentes_final"]

# A. Defeito do passo duplicado: O contra P (mesmos numeros aleatorios, comparacao pareada)
piv = {v: {e: base[v].pivot(index="semente", columns="t", values=e).to_numpy() for e in EST + ["MEMBRESIA"]} for v in V}
iguais = sum(all((piv["O"][e][i, 1:120] == piv["P"][e][i, 2:121]).all() for e in EST) for i in range(30))
A = {"sementes_em_que_O[t]_==_P[t+1]_para_t_de_1_a_119_nos_quatro_estados": int(iguais), "sementes": 30}
dif = piv["P"]["MEMBRESIA"][:, :120] - piv["O"]["MEMBRESIA"][:, :120]  # corrigida menos original, mesmo t
A["rmse_entre_as_series_de_membros_ativos_por_semente"] = {"media": float(np.sqrt((dif ** 2).mean(axis=1)).mean()),
                                                           "dp": float(np.sqrt((dif ** 2).mean(axis=1)).std(ddof=1)),
                                                           "max": float(np.sqrt((dif ** 2).mean(axis=1)).max())}
md = dif.mean(axis=0)
A["diferenca_media_por_passo_(P-O)"] = {"minimo": float(md.min()), "t_do_minimo": int(md.argmin()), "maximo": float(md.max()),
                                        "t_do_maximo": int(md.argmax()), "media_dos_modulos": float(np.abs(dif).mean())}
A["indicadores"] = {}
for k in INDS:
    d = I["P"][k] - I["O"][k]
    A["indicadores"][k] = {"O_media": float(I["O"][k].mean()), "O_dp": float(I["O"][k].std(ddof=1)),
                           "P_media": float(I["P"][k].mean()), "P_dp": float(I["P"][k].std(ddof=1)),
                           "dif_pareada_media": float(d.mean()), "dif_pareada_dp": float(d.std(ddof=1)), "ic95_bootstrap": ic_pareado(d),
                           "sementes_com_diferenca": int((d != 0).sum())}
alvo = np.linspace(40, 600, 120)  # SERIE_ALVO do repositorio
rO = np.sqrt(((piv["O"]["MEMBRESIA"][:, :120] - alvo) ** 2).mean(axis=1)); rP = np.sqrt(((piv["P"]["MEMBRESIA"][:, :120] - alvo) ** 2).mean(axis=1))
A["rmse_contra_o_alvo_linear_do_repositorio"] = {"O_media": float(rO.mean()), "P_media": float(rP.mean()), "dif_pareada_media": float((rP - rO).mean()),
                                                 "dif_pareada_dp": float((rP - rO).std(ddof=1)), "ic95_bootstrap": ic_pareado(rP - rO)}
res["A_passo_duplicado_O_contra_P"] = A

# B. Rede sem semente: mesma semente do modelo, 10 estados do gerador global
Bq = {}
for v in V:
    r = rep[v]
    nh = r.groupby("semente_modelo").hash_serie.nunique()
    q = {"sementes_do_modelo_com_as_10_series_identicas": int((nh == 1).sum()), "series_distintas_no_total_de_300": int(r.hash_serie.nunique())}
    for k in ["pico", "t_pico", "final"]:
        g = r.groupby("semente_modelo")[k]
        vd = float(g.var(ddof=1).mean()); vt = float(r[k].var(ddof=1))
        # a fracao usa somas de quadrados (dentro das sementes sobre o total), para ficar entre 0 e 1
        sqd = float(((r[k] - g.transform("mean")) ** 2).sum()); sqt = float(((r[k] - r[k].mean()) ** 2).sum())
        q[k] = {"dp_dentro_da_mesma_semente": float(np.sqrt(vd)), "dp_total_300": float(np.sqrt(vt)),
                "fracao_da_variancia_dentro_da_mesma_semente": sqd / sqt if sqt else 0.0,
                "amplitude_media_dentro_da_semente": float((g.max() - g.min()).mean()), "amplitude_maxima": float((g.max() - g.min()).max())}
    f = apt[v].aptidao_rmse
    q["aptidao_do_mesmo_individuo_30_avaliacoes"] = {"media": float(f.mean()), "dp": float(f.std(ddof=1)), "min": float(f.min()), "max": float(f.max()),
                                                     "valores_distintos": int(f.round(9).nunique())}
    Bq[v] = q
res["B_rede_sem_semente"] = Bq

# C e D. Comparacao de indicadores entre variantes com fluxos aleatorios diferentes (amostras independentes)
def comparar(x, y):
    o = {}
    for k in INDS:
        o[k] = {f"{x}_media": float(I[x][k].mean()), f"{x}_dp": float(I[x][k].std(ddof=1)), f"{y}_media": float(I[y][k].mean()),
                f"{y}_dp": float(I[y][k].std(ddof=1)), "dif_das_medias": float(I[y][k].mean() - I[x][k].mean()),
                "ic95_bootstrap": ic_independente(I[x][k], I[y][k])}
    return o
res["C_original_contra_corrigida_O_contra_PS"] = comparar("O", "PS")
res["D_ordem_fixa_contra_ordem_sorteada_PS_contra_PSA"] = comparar("PS", "PSA")

# E. Rastreamento e testes
res["E_rastreamento"] = {v: {"duracao_do_entusiasmo_dos_convertidos": var[v]["rastro_duracao_entusiasmo_convertidos_(coletas: agentes)"],
                             "transicoes_nao_crente_para_inativo": var[v]["rastro_transicoes_nao_crente_para_inativo_entre_coletas"],
                             "transicoes_total": var[v]["rastro_transicoes_observadas_total"]} for v in V}
tt = pd.DataFrame({v: {k: ("passou" if t["passou"] else "FALHOU") for k, t in var[v]["testes"].items()} for v in V})
tt.loc["aprovados"] = [f'{var[v]["testes_aprovados"]} de {var[v]["testes_total"]}' for v in V]
tt.to_csv(os.path.join(R, "testes_por_variante.csv"))
res["F_testes_aprovados"] = {v: f'{var[v]["testes_aprovados"]} de {var[v]["testes_total"]}' for v in V}
res["F_testes_que_falham"] = {v: [k for k, t in var[v]["testes"].items() if not t["passou"]] for v in V}

json.dump(res, open(os.path.join(R, "resumo_comparacoes.json"), "w"), indent=2, ensure_ascii=False)
pd.concat({v: I[v] for v in V}, names=["variante"]).to_csv(os.path.join(R, "indicadores_por_semente.csv"))
print(json.dumps(res, indent=2, ensure_ascii=False))

# Figura
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
t = np.arange(120)
a1.plot(t, md, color="k", lw=1.5, label="média de 30 seeds")
sd = dif.std(axis=0, ddof=1)
a1.fill_between(t, md - sd, md + sd, color="k", alpha=0.15, lw=0, label="± 1 desvio padrão")
a1.axhline(0, color="gray", lw=0.8)
a1.set_xlabel("Chamada de step()"); a1.set_ylabel("Diferença em membros ativos (agentes)")
a1.set_title("(a) Variante P menos original, mesma seed"); a1.legend(fontsize=8, frameon=False); a1.grid(alpha=0.3)
r = rep["O"]
a2.scatter(r.semente_modelo, r.pico, s=9, color="#d95f02", alpha=0.7, label="original: 10 execuções por seed")
rs = rep["S"].groupby("semente_modelo").pico.first()
a2.scatter(rs.index, rs.values, s=28, marker="_", color="k", label="variante S: 10 execuções idênticas")
a2.set_xlabel("Seed do modelo"); a2.set_ylabel("Pico de membros ativos (agentes)")
a2.set_title("(b) Mesma seed do modelo, gerador global variando"); a2.grid(alpha=0.3)
a2.set_ylim(120, 425); a2.legend(fontsize=8, frameon=True, loc="lower left", ncol=1)
fig.tight_layout(); fig.savefig(os.path.join(R, "figura_efeito_dos_defeitos.png"), dpi=160)
