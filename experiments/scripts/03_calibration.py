"""Experimento 3: calibracao por algoritmo genetico com o calibracao_ga.py do repositorio.

O modulo e importado sem alteracao e a funcao main_ga() dele e chamada como esta.
O que este script acrescenta, por fora do codigo original:
  1. sementes dos geradores globais (random e numpy), que o original nao fixa.
  2. avaliacao em paralelo (toolbox.map com multiprocessing), para caber em poucos minutos.
  3. semente global fixa antes de cada avaliacao, para que as redes das 3 repeticoes
     sejam as mesmas para todo individuo (a aptidao passa a ser deterministica).
Alvos:
  linear    = SERIE_ALVO do repositorio, np.linspace(40, 600, 120). E um alvo sintetico, nao e dado real.
  sintetico = media da membresia de 30 simulacoes com parametros conhecidos (os padrao do modelo).
              Serve para testar se o GA recupera parametros conhecidos.
"""
import argparse, json, multiprocessing as mp, os, random, sys, time
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--codigo", required=True)
ap.add_argument("--saida", required=True)
ap.add_argument("--alvo", choices=["linear", "sintetico"], required=True)
ap.add_argument("--resumo-base", help="01_base_resumo_por_passo.csv (para o alvo sintetico)")
ap.add_argument("--sementes-ga", type=int, nargs="+", default=[1, 2, 3])
ap.add_argument("--processos", type=int, default=10)
a = ap.parse_args()
sys.path.insert(0, a.codigo)
import calibracao_ga as cg  # noqa: E402
from common import importar_modelo, rodar  # noqa: E402
mod = importar_modelo(a.codigo)
os.makedirs(a.saida, exist_ok=True)

VERDADEIRO = {"beta": 0.05, "tau": 12, "delta": 3, "proporcao_inicial": 0.05, "p_saida": 0.01}
if a.alvo == "sintetico":
    cg.SERIE_ALVO = pd.read_csv(a.resumo_base)["MEMBRESIA_mean"].values
SEMENTE_AVALIACAO = 42
_orig = cg.avaliar_fitness


def avaliar(ind):
    random.seed(SEMENTE_AVALIACAO)
    np.random.seed(SEMENTE_AVALIACAO)
    return _orig(ind)


def decodificar(ind):
    v = [float(np.clip(ind[i], *cg.BOUNDS[i])) for i in range(5)]
    return {"beta": v[0], "tau": max(1, int(round(v[1]))), "delta": max(1, int(round(v[2]))),
            "proporcao_inicial": v[3], "p_saida": v[4]}


if __name__ == "__main__":
    pool = mp.get_context("fork").Pool(a.processos)
    n_aval = {"n": 0}

    def mapa(f, itens):
        itens = list(itens)
        n_aval["n"] += len(itens)
        return pool.map(f, itens)

    cg.toolbox.register("evaluate", avaliar)
    cg.toolbox.register("map", mapa)

    logs, melhores = [], []
    for sga in a.sementes_ga:
        random.seed(sga); np.random.seed(sga)
        n_aval["n"] = 0
        t0 = time.perf_counter()
        melhor, log = cg.main_ga()
        dt = time.perf_counter() - t0
        for reg in log:
            logs.append({"alvo": a.alvo, "semente_ga": sga, "geracao": reg["gen"], "rmse_min": reg["min"], "rmse_medio": reg["avg"]})
        d = decodificar(melhor)
        fora = sum(1 for i in range(5) if not (cg.BOUNDS[i][0] <= melhor[i] <= cg.BOUNDS[i][1]))
        melhores.append({"alvo": a.alvo, "semente_ga": sga, "rmse_melhor": melhor.fitness.values[0], **d,
                         "genes_brutos": json.dumps([float(x) for x in melhor]), "genes_fora_dos_limites": fora,
                         "avaliacoes": n_aval["n"], "simulacoes": n_aval["n"] * cg.NUM_REPETICOES, "tempo_s": round(dt, 1)})
        print(melhores[-1])
    pool.close()
    pd.DataFrame(logs).to_csv(os.path.join(a.saida, f"03_ga_{a.alvo}_convergencia.csv"), index=False)
    mel = pd.DataFrame(melhores)

    # Reavaliacao do melhor individuo de cada rodada com 30 sementes independentes (101 a 130)
    curvas = []
    for i, linha in mel.iterrows():
        p = {k: linha[k] for k in ["beta", "tau", "delta", "proporcao_inicial", "p_saida"]}
        p["tau"], p["delta"] = int(p["tau"]), int(p["delta"])
        series = np.array([rodar(mod, s, **p)[0]["MEMBRESIA"].values for s in range(101, 131)])
        rm = [float(np.sqrt(np.mean((x - cg.SERIE_ALVO) ** 2))) for x in series]
        mel.loc[i, "rmse_reavaliado_media_30"] = np.mean(rm)
        mel.loc[i, "rmse_reavaliado_dp_30"] = np.std(rm, ddof=1)
        for t in range(series.shape[1]):
            curvas.append({"alvo": a.alvo, "semente_ga": linha["semente_ga"], "t": t, "alvo_valor": float(cg.SERIE_ALVO[t]),
                           "membresia_media": series[:, t].mean(), "membresia_dp": series[:, t].std(ddof=1)})
    mel.to_csv(os.path.join(a.saida, f"03_ga_{a.alvo}_melhores.csv"), index=False)
    cur = pd.DataFrame(curvas); cur.round(3).to_csv(os.path.join(a.saida, f"03_ga_{a.alvo}_curvas.csv"), index=False)
    print(mel.drop(columns="genes_brutos").to_string())

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lg = pd.DataFrame(logs)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.5))
    for sga, g in lg.groupby("semente_ga"):
        l, = a1.plot(g.geracao, g.rmse_min, marker="o", ms=4, label=f"mínimo, semente {sga}")
        a1.plot(g.geracao, g.rmse_medio, ls="--", color=l.get_color(), alpha=0.6, label=f"médio, semente {sga}")
    a1.set_xlabel("Geração"); a1.set_ylabel("RMSE (agentes)"); a1.set_title("Convergência do algoritmo genético")
    a1.legend(fontsize=7, frameon=False); a1.grid(alpha=0.3)
    a2.plot(range(len(cg.SERIE_ALVO)), cg.SERIE_ALVO, "k-", lw=2,
            label="alvo sintético (linear 40 a 600)" if a.alvo == "linear" else "alvo sintético (média de 30 simulações, parâmetros padrão)")
    for sga, g in cur.groupby("semente_ga"):
        l, = a2.plot(g.t, g.membresia_media, label=f"melhor indivíduo, semente {int(sga)}")
        a2.fill_between(g.t, g.membresia_media - g.membresia_dp, g.membresia_media + g.membresia_dp, color=l.get_color(), alpha=0.15, lw=0)
    a2.set_xlabel("Passo de simulação"); a2.set_ylabel("Membresia (entusiastas + discípulos)")
    a2.set_title("Melhor indivíduo reavaliado com 30 sementes"); a2.legend(fontsize=7, frameon=False); a2.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(a.saida, f"03_ga_{a.alvo}.png"), dpi=160)
