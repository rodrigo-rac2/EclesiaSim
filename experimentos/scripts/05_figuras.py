"""Redesenha as quatro figuras a partir dos CSV ja gravados em resultados/.

Nao executa nenhuma simulacao: le os mesmos dados e muda so os rotulos
(titulos, eixos e legendas), para que usem os termos do relatorio final.

Uso (de dentro de scripts/):  python 05_figuras.py --resultados ../resultados
"""
import argparse, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--resultados", default="../resultados")
a = ap.parse_args()
R = a.resultados
SEEDS = r"$\mathit{seeds}$"
ATIVOS = "Membros ativos (entusiastas + discípulos)"


def br(v):
    """Numero com virgula decimal, sem zeros sobrando."""
    v = float(v)
    return (str(int(v)) if v == int(v) else repr(v)).replace(".", ",")


# ---------------------------------------------------------------- Figura 1
res = pd.read_csv(os.path.join(R, "01_base_resumo_por_passo.csv"), index_col="t")
n_seeds = pd.read_csv(os.path.join(R, "01_base_indicadores_por_semente.csv")).shape[0]
cores = {"NAO_CRENTE": "#7f7f7f", "ENTUSIASTA": "#d95f02", "DISCIPULO": "#1b9e77", "INATIVO": "#7570b3", "MEMBRESIA": "#000000"}
rot = {"NAO_CRENTE": "Não crentes", "ENTUSIASTA": "Entusiastas", "DISCIPULO": "Discípulos", "INATIVO": "Inativos", "MEMBRESIA": ATIVOS}
fig, ax = plt.subplots(figsize=(7.5, 4.5))
for e in cores:
    m, d = res[f"{e}_mean"], res[f"{e}_std"]
    ax.plot(res.index, m, color=cores[e], label=rot[e], lw=2 if e == "MEMBRESIA" else 1.4, ls="--" if e == "MEMBRESIA" else "-")
    ax.fill_between(res.index, m - d, m + d, color=cores[e], alpha=0.15, lw=0)
ax.set_xlabel("Passo de simulação"); ax.set_ylabel("Número de agentes")
ax.set_title(f"Execução de referência: média e desvio padrão de {n_seeds} {SEEDS}")
ax.legend(fontsize=8, frameon=False); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(R, "01_base.png"), dpi=160); plt.close(fig)

# ---------------------------------------------------------------- Figura 2
PADRAO = {"beta": 0.05, "tau": 12, "delta": 3, "p_saida": 0.01, "proporcao_inicial": 0.05, "probabilidade_p": 0.1}
nomes = {"beta": "beta (probabilidade de conversão por contato)", "tau": "tau (duração do entusiasmo, em passos)",
         "delta": "delta (número máximo de conexões para o segundo sorteio)", "p_saida": "p_saida (probabilidade de saída por passo)",
         "proporcao_inicial": "proporcao_inicial (probabilidade de começar como entusiasta)",
         "probabilidade_p": "probabilidade_p (probabilidade de reconexão da rede)"}
sens = pd.read_csv(os.path.join(R, "02_sensibilidade_resumo.csv"))
n_sens = pd.read_csv(os.path.join(R, "02_sensibilidade_bruto.csv")).semente.nunique()
fig, axs = plt.subplots(2, 3, figsize=(12.5, 6.8))
for ax, par in zip(axs.ravel(), nomes):
    r = sens[sens.parametro == par]
    val = [float(v) for v in r.valor]
    x = range(len(r))
    for col, cor, leg in [("membresia_pico", "#d95f02", "Membros ativos no pico"), ("membresia_final", "#1b9e77", "Membros ativos no passo 119"),
                          ("inativos_final", "#7570b3", "Inativos no passo 119"), ("nao_crentes_final", "#7f7f7f", "Não crentes no passo 119")]:
        ax.errorbar(x, r[col + "_mean"], yerr=r[col + "_std"], marker="o", ms=4, capsize=3, color=cor, label=leg, lw=1.3)
    ax.set_xticks(list(x)); ax.set_xticklabels([br(v) for v in val]); ax.set_xlabel(nomes[par], fontsize=9); ax.grid(alpha=0.3)
    ax.axvline(val.index(float(PADRAO[par])), color="k", ls=":", lw=0.8)
axs[0, 0].set_ylabel("Número de agentes"); axs[1, 0].set_ylabel("Número de agentes"); axs[0, 0].legend(fontsize=7, frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.6))
fig.suptitle(f"Análise de sensibilidade, um parâmetro por vez: {n_sens} {SEEDS} por valor (linha pontilhada: valor padrão)")
fig.tight_layout(); fig.savefig(os.path.join(R, "02_sensibilidade.png"), dpi=160); plt.close(fig)

# ---------------------------------------------------------------- Figuras 3 e 4
ALVO = {"linear": "série-alvo do repositório (reta de 40 a 600)",
        "sintetico": "alvo sintético (média das 30 execuções com os parâmetros padrão)"}
for alvo in ALVO:
    lg = pd.read_csv(os.path.join(R, f"03_ga_{alvo}_convergencia.csv"))
    cur = pd.read_csv(os.path.join(R, f"03_ga_{alvo}_curvas.csv"))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.5))
    for sga, g in lg.groupby("semente_ga"):
        l, = a1.plot(g.geracao, g.rmse_min, marker="o", ms=4, label=f"RMSE mínimo, rodada {sga}")
        a1.plot(g.geracao, g.rmse_medio, ls="--", color=l.get_color(), alpha=0.6, label=f"RMSE médio, rodada {sga}")
    a1.set_xlabel("Geração"); a1.set_ylabel("RMSE (número de agentes)"); a1.set_title("Convergência do algoritmo genético")
    a1.legend(fontsize=7, frameon=False); a1.grid(alpha=0.3)
    primeiro = cur[cur.semente_ga == cur.semente_ga.iloc[0]]
    a2.plot(primeiro.t, primeiro.alvo_valor, "k-", lw=2, label=ALVO[alvo])
    for sga, g in cur.groupby("semente_ga"):
        l, = a2.plot(g.t, g.membresia_media, label=f"melhor indivíduo, rodada {int(sga)}")
        a2.fill_between(g.t, g.membresia_media - g.membresia_dp, g.membresia_media + g.membresia_dp, color=l.get_color(), alpha=0.15, lw=0)
    a2.set_xlabel("Passo de simulação"); a2.set_ylabel(ATIVOS)
    a2.set_title(f"Melhor indivíduo executado com 30 novas {SEEDS}"); a2.legend(fontsize=7, frameon=False); a2.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(R, f"03_ga_{alvo}.png"), dpi=160); plt.close(fig)
print("figuras gravadas em", R)
