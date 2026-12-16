"""Recalcula, a partir dos arquivos brutos, cada numero citado no artigo do CIbSE.
Uso: python confere.py <pasta resultados> <pasta recorte/resultados>"""
import sys, json, math
import numpy as np, pandas as pd
R, V = sys.argv[1], sys.argv[2]
ok = []; bad = []
def chk(nome, obtido, artigo, casas=1):
    o = round(float(obtido), casas)
    (ok if abs(o - artigo) < 10**-casas / 2 + 1e-9 else bad).append((nome, o, artigo))
    print(("OK   " if abs(o - artigo) < 10**-casas / 2 + 1e-9 else "ERRO ") + f"{nome}: obtido {o} | artigo {artigo}")

# ---------- 4.3 execucao de referencia
b = pd.read_csv(f"{R}/01_base_bruto.csv")
g = b.groupby("semente")
chk("sementes na base", g.ngroups, 30, 0)
chk("pontos por serie", len(b) / g.ngroups, 120, 0)
ini = b[b.t == 0].MEMBRESIA; fim = b[b.t == 119].MEMBRESIA
pico = g.MEMBRESIA.max(); tp = g.apply(lambda d: d.t.values[d.MEMBRESIA.values.argmax()])
chk("ativos iniciais (media)", ini.mean(), 50.4)
chk("pico medio", pico.mean(), 311.8); chk("pico dp", pico.std(ddof=1), 36.8)
chk("passo do pico (media)", tp.mean(), 38, 0)
chk("final medio (t=119)", fim.mean(), 159.0); chk("final dp", fim.std(ddof=1), 21.7)
chk("soma dos estados = 1000 em toda coleta", (b[["NAO_CRENTE","ENTUSIASTA","DISCIPULO","INATIVO"]].sum(axis=1) == 1000).all(), 1, 0)

# ---------- 4.3 sensibilidade
s = pd.read_csv(f"{R}/02_sensibilidade_bruto.csv")
chk("simulacoes de sensibilidade", len(s), 300, 0)
chk("sementes por valor (min)", s.groupby(["parametro","valor"]).size().min(), 10, 0)
chk("sementes por valor (max)", s.groupby(["parametro","valor"]).size().max(), 10, 0)
m = s.groupby(["parametro","valor"]).mean(numeric_only=True)
print("valores testados:", {p: sorted(set(v for (pp, v) in m.index if pp == p)) for p in sorted(set(i[0] for i in m.index))})
def val(p, v, col):
    x = m.loc[p]; return x.loc[[i for i in x.index if float(i) == float(v)][0], col]
chk("pico com beta 0,05", val("beta", 0.05, "membresia_pico"), 310.5)
chk("pico com beta 0,10", val("beta", 0.10, "membresia_pico"), 697.0)
chk("pico com tau 24", val("tau", 24, "membresia_pico"), 573.5)
chk("final sem saida", val("p_saida", 0.0, "membresia_final"), 554.6)
chk("final com p_saida 0,05", val("p_saida", 0.05, "membresia_final"), 1.0)
chk("final com delta 3", val("delta", 3, "membresia_final"), 153.0)
chk("final com delta 4", val("delta", 4, "membresia_final"), 73.7)

# ---------- 4.4 calibracao
for alvo, g0, gf in (("linear", (130.0, 179.8), (25.8, 51.7)), ("sintetico", (60.7, 69.3), (21.0, 23.0))):
    c = pd.read_csv(f"{R}/03_ga_{alvo}_convergencia.csv")
    chk(f"{alvo}: rodadas", c.semente_ga.nunique(), 3, 0)
    chk(f"{alvo}: ultima geracao", c.geracao.max(), 10, 0)
    z = c[c.geracao == 0].rmse_min; f = c[c.geracao == c.geracao.max()].rmse_min
    chk(f"{alvo}: ger 0 min", z.min(), g0[0]); chk(f"{alvo}: ger 0 max", z.max(), g0[1])
    mr = c.groupby("semente_ga").rmse_min.min() if alvo == "linear" else f  # linear: menor da rodada inteira
    chk(f"{alvo}: menor final min", mr.min(), gf[0]); chk(f"{alvo}: menor final max", mr.max(), gf[1])
    # o minimo da ultima geracao e o menor de toda a rodada?
    print("   menor rmse_min de toda a rodada, por semente:", c.groupby("semente_ga").rmse_min.min().round(1).tolist(),
          "| na ultima geracao:", f.round(1).tolist())
mel = pd.read_csv(f"{R}/03_ga_sintetico_melhores.csv")
tab = [(0.033, 53, 2, 0.091, 0.025, 22.1, 30.6, 9.0), (0.036, 30, 1, 0.070, 0.021, 21.0, 29.9, 11.4), (0.029, 54, 5, 0.110, 0.011, 23.0, 27.9, 7.5)]
for (i, r), t in zip(mel.iterrows(), tab):
    n = f"Tabela 2, rodada {i+1}"
    chk(n + " beta", r.beta, t[0], 3); chk(n + " tau", r.tau, t[1], 0); chk(n + " delta", r.delta, t[2], 0)
    chk(n + " prop", r.proporcao_inicial, t[3], 3); chk(n + " p_saida", r.p_saida, t[4], 3)
    chk(n + " fitness", r.rmse_melhor, t[5]); chk(n + " RMSE 30", r.rmse_reavaliado_media_30, t[6]); chk(n + " dp 30", r.rmse_reavaliado_dp_30, t[7])
p = json.load(open(f"{R}/04_piso_ruido.json"))
chk("alvo: fitness", p["aptidao_ga_parametros_verdadeiros"], 47.3)
chk("alvo: RMSE 30", p["rmse_parametros_verdadeiros_media_30"], 33.8)
chk("alvo: dp 30", p["rmse_parametros_verdadeiros_dp_30"], 17.9)
dp = p["rmse_parametros_verdadeiros_dp_30"]; mu = p["rmse_parametros_verdadeiros_media_30"]
chk("erro padrao da media de 3 (dp/raiz(3))", dp / math.sqrt(3), 10.3)
difs = sorted(mu - mel.rmse_reavaliado_media_30)
chk("menor diferenca", difs[0], 3.2); chk("maior diferenca", difs[-1], 5.9)
print("   diferencas sem arredondar:", [round(d, 3) for d in difs], "| erro padrao sem arredondar:", round(dp / math.sqrt(3), 3))
print("   pelas casas da tabela: 33,8-30,6 =", round(33.8-30.6,1), "| 33,8-27,9 =", round(33.8-27.9,1), "| 17,9/raiz(3) =", round(17.9/math.sqrt(3),2))
chk("sigma da mutacao / largura de p_saida", 1.5 / 0.05, 30, 0)

# ---------- 4.2 variantes
t = pd.read_csv(f"{V}/testes_por_variante.csv", index_col=0)
for v, n in (("O", 6), ("P", 9), ("S", 7), ("PS", 10)):
    chk(f"testes aprovados {v}", (t[v] == "passou").sum(), n, 0)
chk("numero de testes", sum(i.startswith("T") for i in t.index), 10, 0)
print(t[["O","P","S","PS"]].to_string())
O = pd.read_csv(f"{V}/base_O.csv"); P = pd.read_csv(f"{V}/base_P.csv"); PS = pd.read_csv(f"{V}/base_PS.csv")
est = ["NAO_CRENTE","ENTUSIASTA","DISCIPULO","INATIVO"]
iguais = 0
for sm in sorted(O.semente.unique()):
    o = O[O.semente == sm].sort_values("t"); q = P[P.semente == sm].sort_values("t")
    T = min(o.t.max(), q.t.max() - 1)
    a = o[(o.t >= 1) & (o.t <= T)][est].values; c = q[(q.t >= 2) & (q.t <= T + 1)][est].values
    iguais += int((a == c).all())
chk("sementes em que O[t] = P[t+1], quatro estados", iguais, 30, 0)
def ind(D):
    D = D[D.t <= 119]; gg = D.groupby("semente")
    return gg.MEMBRESIA.max(), gg.apply(lambda d: d.t.values[d.MEMBRESIA.values.argmax()]), D[D.t == 119].set_index("semente").MEMBRESIA
po, to, fo = ind(O); pp, tpp, fp = ind(P); pps, tps, fps = ind(PS)
chk("sementes com pico diferente (O x P)", (po != pp).sum(), 0, 0)
chk("sementes com passo do pico +1 (O x P)", ((tpp - to) == 1).sum(), 30, 0)
d = (P[P.t<=119].groupby("t").MEMBRESIA.mean() - O[O.t<=119].groupby("t").MEMBRESIA.mean())
chk("maior diferenca media por passo (P-O)", d.min(), -13.3); chk("chamada da maior diferenca", d.idxmin(), 6, 0)
chk("pico medio O", po.mean(), 311.8); chk("pico medio PS", pps.mean(), 301.6); chk("diferenca PS-O", pps.mean() - po.mean(), -10.2)
# bootstrap percentil independente (diferenca de medias, amostras independentes), 10.000 reamostragens
rng = np.random.default_rng(12345); a = po.values; c = pps.values
bs = [c[rng.integers(0, 30, 30)].mean() - a[rng.integers(0, 30, 30)].mean() for _ in range(10000)]
lo, hi = np.percentile(bs, [2.5, 97.5]); print(f"   IC95 bootstrap refeito com outro gerador: [{lo:.1f}, {hi:.1f}] | artigo [-27,8, 8,6]")
rc = json.load(open(f"{V}/resumo_comparacoes.json"))
C = rc["C_original_contra_corrigida_O_contra_PS"]
chk("IC inferior (arquivo)", C["pico"]["ic95_bootstrap"][0], -27.8); chk("IC superior (arquivo)", C["pico"]["ic95_bootstrap"][1], 8.6)
chk("demais ICs incluem zero", all(C[k]["ic95_bootstrap"][0] < 0 < C[k]["ic95_bootstrap"][1] for k in C), 1, 0)
ro = pd.read_csv(f"{V}/repetibilidade_O.csv"); rs = pd.read_csv(f"{V}/repetibilidade_S.csv")
chk("series distintas em O", ro.hash_serie.nunique(), 300, 0)
chk("execucoes por seed", ro.groupby("semente_modelo").size().min(), 10, 0)
amp = ro.groupby("semente_modelo").pico.agg(lambda x: x.max() - x.min())
chk("amplitude media do pico", amp.mean(), 99.9); chk("amplitude maxima", amp.max(), 180, 0)
# parcela da variancia: soma de quadrados dentro das seeds sobre a soma de quadrados total
within = ((ro.pico - ro.groupby("semente_modelo").pico.transform("mean")) ** 2).sum(); total = ((ro.pico - ro.pico.mean()) ** 2).sum()
chk("fracao da variancia dentro da seed (%)", 100 * within / total, 44.9)
print("   fracao sem arredondar:", round(within / total, 4))
chk("series distintas em S", rs.hash_serie.nunique(), 30, 0)
chk("seeds de S com 10 execucoes identicas", (rs.groupby("semente_modelo").hash_serie.nunique() == 1).sum(), 30, 0)
ao = pd.read_csv(f"{V}/aptidao_O.csv").aptidao_rmse; as_ = pd.read_csv(f"{V}/aptidao_S.csv").aptidao_rmse
chk("fitness O: avaliacoes", len(ao), 30, 0); chk("fitness O: valores distintos", ao.nunique(), 30, 0)
chk("fitness O: min", ao.min(), 197.8); chk("fitness O: max", ao.max(), 229.0)
chk("fitness S: valores distintos", as_.round(9).nunique(), 1, 0)
print(f"\nTOTAL: {len(ok)} conferem, {len(bad)} divergem"); [print("  DIVERGE:", x) for x in bad]
