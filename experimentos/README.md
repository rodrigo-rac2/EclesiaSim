# Experimentos do EclesiaSim

Esta pasta reúne os programas, as correções e os dados das simulações do EclesiaSim. Todos os dados são saídas de simulação e não envolvem pessoas.

## Versões do código

- Versão original: marca `versao-original` (commit `1d8fb91`).
- Versão corrigida: ramo `main`. As duas correções estão em `verificacao/correcoes/`.

## Ambiente

Python 3.13.12, Mesa 3.1.2, NetworkX 2.8.8, DEAP 1.4.3, pandas 2.3.3 e NumPy 2.3.3. A lista completa está em `versoes-pip-freeze.txt`.

```bash
python3.13 -m venv venv
venv/bin/pip install -r experimentos/scripts/requirements-utf8.txt pytest
```

## Testes de verificação

```bash
venv/bin/python -m pytest tests
```

A versão corrigida é aprovada nos dez testes. A versão original é aprovada em seis e falha nos testes 2, 3, 4 e 9.

## Como repetir os experimentos

Os experimentos de `resultados/` foram feitos com a versão original. Para repeti-los, o código original é copiado para uma pasta à parte.

```bash
git worktree add ../eclesiasim-original versao-original
cd experimentos/scripts
COD=../../../eclesiasim-original/eclesiasim
OUT=../resultados
python 00_verificacao.py   --codigo $COD --saida $OUT/00_verificacao.json
python 01_base.py          --codigo $COD --saida $OUT
python 02_sensibilidade.py --codigo $COD --saida $OUT
python 03_calibracao.py    --codigo $COD --saida $OUT --alvo linear
python 03_calibracao.py    --codigo $COD --saida $OUT --alvo sintetico --resumo-base $OUT/01_base_resumo_por_passo.csv
python 04_piso_ruido.py    --codigo $COD --resumo-base $OUT/01_base_resumo_por_passo.csv --saida $OUT/04_piso_ruido.json
```

A comparação entre as variantes do código fica em `verificacao/`.

```bash
cd experimentos/verificacao
sh scripts/00_montar_variantes.sh ../../../eclesiasim-original variantes
cd scripts
for V in O P S PS PSA; do
  python 10_executar_variante.py --codigo ../variantes/$V/eclesiasim --rotulo $V --saida ../resultados
done
python 20_analise.py --resultados ../resultados
```

As variantes são cinco: O (original), P (um passo por chamada), S (*seed* repassada à rede), PS (as duas correções) e PSA (PS com ordem de ativação sorteada).

O programa `scripts/06_confere_numeros_do_artigo.py` recalcula, a partir dos arquivos brutos, os números publicados.

```bash
python 06_confere_numeros_do_artigo.py ../resultados ../verificacao/resultados
```

## Arquivos de resultado

| Arquivo | Conteúdo |
|---|---|
| `resultados/01_base_*` | Execução de referência, 30 *seeds*, 120 pontos |
| `resultados/02_sensibilidade_*` | Análise de sensibilidade, um parâmetro por vez, 300 simulações |
| `resultados/03_ga_linear_*` | Calibração contra a reta de 40 a 600 membros |
| `resultados/03_ga_sintetico_*` e `04_piso_ruido.json` | Recuperação de parâmetros conhecidos |
| `verificacao/resultados/testes_por_variante.csv` | Resultado dos dez testes em cada variante |
| `verificacao/resultados/base_*`, `repetibilidade_*` e `aptidao_*` | Séries, repetibilidade e função de aptidão em cada variante |
| `verificacao/resultados/resumo_comparacoes.json` | Comparações entre as variantes |

Nos arquivos, a coluna `semente` guarda a *seed* da simulação.
