# Verificações do artigo aplicadas a outros simuladores

Esta pasta contém apenas código e resultados próprios. O código de terceiros é clonado e executado em `$CACHE/` e não é copiado para cá.

## Conteúdo

- `00-protocolo-fixado-antes-dos-resultados.md` e `01-adendo-ao-protocolo.md`: critérios e regras fixados antes das execuções.
- `comum/ga_comum.py`: o algoritmo genético de `eclesiasim/calibracao_ga.py`, com os limites e a simulação recebidos de um adaptador.
- `adaptadores/`: um arquivo por simulador, com os parâmetros, os limites de busca e a função que executa uma simulação.
- `testes/`: os testes de propriedades em pytest, um arquivo por simulador.
- `repetibilidade.py`, `recuperacao.py`, `efeitos.py`: programas das verificações.
- `resultados/`: saídas dos testes (texto), tabelas (CSV) e resumos (JSON).

## Simuladores e versões

| Simulador | Origem | Versão | Ambiente |
|---|---|---|---|
| Virus on Network | https://github.com/mesa/mesa, `mesa/examples/basic/virus_on_network` | Mesa 3.5.4 (`ff4951c`) e ramo principal (`38235d1`) | Python 3.13.12, `venv-mesa` e `venv-mesa-main` |
| COVID-Agent-Based-Model | https://github.com/DemetersSon83/COVID-Agent-Based-Model | `ca657ed`, com `mesa_SIR` 0.0.3 (PyPI) | Python 3.12.9, Mesa 0.8.7, `venv-covid` |
| ABM_Epidemic | https://github.com/willyrv/ABM_Epidemic | `aa56af4` | Python 3.12.9, Mesa 0.8.7, `venv-epidemic` |
| EclesiaSim (controle) | https://github.com/rodrigo-rac2/EclesiaSim | marca `versao-original` (`1d8fb91`) | Python 3.13.12, Mesa 3.1.2, `venv-eclesiasim` |

As listas completas de pacotes estão em `resultados/ambiente_*.txt`.

## Preparação

```bash
C=~/eclesiasim-outros-simuladores   # pasta de trabalho, fora do repositório; a variável ECLESIASIM_CACHE indica outra
mkdir -p $C/repos $C/resultados && cd $C
git clone https://github.com/mesa/mesa.git repos/mesa && git -C repos/mesa checkout 38235d103ef2fe8ff97c3cf700b1396632dc0823
git clone https://github.com/DemetersSon83/COVID-Agent-Based-Model.git repos/covid-abm && git -C repos/covid-abm checkout ca657ed9c9a69c5d70bc1d779a92fb355d648d54
git clone https://github.com/willyrv/ABM_Epidemic.git repos/abm-epidemic && git -C repos/abm-epidemic checkout aa56af4c7e2277f344191765c428a1400f707e16
mkdir eclesiasim-versao-original && git -C <clone do EclesiaSim> archive versao-original | tar -x -C eclesiasim-versao-original

uv venv -p 3.13 venv-mesa && uv pip install -p venv-mesa/bin/python mesa==3.5.4 networkx deap==1.4.3 pytest pandas numpy
uv venv -p 3.13 venv-mesa-main && uv pip install -p venv-mesa-main/bin/python -e repos/mesa networkx deap==1.4.3 pytest pandas pyarrow
uv venv -p 3.12 venv-covid && uv pip install -p venv-covid/bin/python mesa==0.8.7 mesa_SIR matplotlib deap==1.4.3 pytest "setuptools<81"
uv venv -p 3.12 venv-epidemic && uv pip install -p venv-epidemic/bin/python mesa==0.8.7 deap==1.4.3 pytest "setuptools<81"
uv venv -p 3.13 venv-eclesiasim && uv pip install -p venv-eclesiasim/bin/python mesa==3.1.2 networkx==2.8.8 numpy==2.3.3 pandas==2.3.3 deap==1.4.3

uv venv -p 3.12 venv-epidemic-mesa1 && uv pip install -p venv-epidemic-mesa1/bin/python mesa==1.2.1 pytest "setuptools<81"

# cópia do ABM_Epidemic com a correção de uma linha, usada só para medir o efeito do defeito
mkdir -p repos-corrigidos && cp -R repos/abm-epidemic repos-corrigidos/abm-epidemic
sed -i '' 's/1 - p\*\*len(infecteds)/1 - (1 - p)**len(infecteds)/' repos-corrigidos/abm-epidemic/ABM_epidemic_model/model.py
```

## Execução

Os comandos são executados a partir desta pasta, com `export PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg` e `R=$C/resultados`. Os resultados foram gravados em `$R` e copiados depois para `resultados/`. A criação de um arquivo `PARAR` em `$C` interrompe os programas antes da etapa seguinte.

```bash
# 1. Testes de propriedades
$C/venv-mesa/bin/python -m pytest -p no:cacheprovider testes/test_mesa_virus.py -v -s --tb=line > $R/testes_mesa_virus_3.5.4.txt
MESA_FONTE=$C/repos/mesa $C/venv-mesa-main/bin/python -m pytest -p no:cacheprovider testes/test_mesa_virus.py -v -s --tb=line > $R/testes_mesa_virus_main_38235d1.txt
$C/venv-covid/bin/python -m pytest -p no:cacheprovider testes/test_covid_abm.py -v -s --tb=short > $R/testes_covid_abm.txt
$C/venv-epidemic/bin/python -m pytest -p no:cacheprovider testes/test_abm_epidemic.py -v -s --tb=short > $R/testes_abm_epidemic_execucao1.txt   # repetido em execucao2 e execucao3
$C/venv-epidemic-mesa1/bin/python -m pytest -p no:cacheprovider testes/test_abm_epidemic.py -v -s --tb=line > $R/testes_abm_epidemic_mesa_1.2.1.txt   # mesma bateria com o Mesa 1.2.1

# 2. Repetibilidade
$C/venv-mesa/bin/python repetibilidade.py --sim mesa_virus --saida $R
VIRUS_NUM_NODES=1000 $C/venv-mesa/bin/python repetibilidade.py --sim mesa_virus --saida $R
MESA_FONTE=$C/repos/mesa $C/venv-mesa-main/bin/python repetibilidade.py --sim mesa_virus --saida $R
MESA_FONTE=$C/repos/mesa VIRUS_NUM_NODES=1000 $C/venv-mesa-main/bin/python repetibilidade.py --sim mesa_virus --saida $R
$C/venv-covid/bin/python repetibilidade.py --sim covid_abm --saida $R   # repetido em execucao2 (só o JSON)
$C/venv-epidemic/bin/python repetibilidade.py --sim abm_epidemic --saida $R   # repetido em execucao2 a execucao5 (só o JSON)

# 3. Recuperação de parâmetros (4 processos)
$C/venv-eclesiasim/bin/python recuperacao.py --sim eclesiasim_original --saida $R   # controle: reproduz a Tabela 2 do artigo
$C/venv-mesa/bin/python recuperacao.py --sim mesa_virus --saida $R
VIRUS_NUM_NODES=1000 $C/venv-mesa/bin/python recuperacao.py --sim mesa_virus --saida $R
$C/venv-covid/bin/python recuperacao.py --sim covid_abm --saida $R
$C/venv-epidemic/bin/python recuperacao.py --sim abm_epidemic --saida $R

# 4. Efeito dos achados sobre a saída
$C/venv-epidemic/bin/python efeitos.py --sim abm_epidemic --saida $R
ABM_EPIDEMIC_REPO=$C/repos-corrigidos/abm-epidemic $C/venv-epidemic/bin/python efeitos.py --sim abm_epidemic --saida $R
$C/venv-covid/bin/python efeitos.py --sim covid_abm --saida $R
```

## Como ler os resultados

- Séries distintas (`series_distintas`): número de séries diferentes entre as 300 execuções de uma condição. A *seed* não entra na comparação, como nos programas do artigo.
- Parcela da variância dentro da *seed* (`parcela_da_variancia_dentro_da_seed`): soma de quadrados do pico dentro das *seeds* dividida pela soma de quadrados total. O valor fica entre 0 e 1.
- Séries distintas entre as 30 *seeds* (`series_distintas_entre_30_seeds`): os geradores globais voltam ao mesmo estado antes de cada *seed*, e só a *seed* do modelo muda. O valor é 30 nos seis arquivos.
- Passo de um evento em `efeitos_*.json`: as estatísticas usam só as execuções em que o evento ocorreu. O campo `execucoes_em_que_ocorreu` traz essa contagem, e as estatísticas são `null` quando o evento não ocorre em nenhuma execução. Na cópia corrigida do ABM_Epidemic, os suscetíveis não chegam a zero em nenhuma das 30 execuções.

## Resultados que mudam de uma execução do programa para outra

Os resultados do Virus on Network e as condições A e B do COVID-Agent-Based-Model são iguais em toda execução do programa. Os resultados abaixo não são.

- ABM_Epidemic, condições A e B, e `efeitos_abm_epidemic*.json`. O Mesa 0.8.7 guarda os agentes de cada célula da grade em um conjunto (`set`). A ordem de percurso de um conjunto de objetos depende do endereço de memória de cada objeto, e o modelo sorteia a infecção dos suscetíveis nessa ordem. O programa fixa a *seed* do modelo e os geradores globais, e a ordem ainda muda. Com o Mesa 1.2.1, que guarda os agentes em listas, a mesma *seed* repete a execução (`testes_abm_epidemic_mesa_1.2.1.txt`).
- ABM_Epidemic e COVID-Agent-Based-Model, condição C. Sem o argumento *seed*, o Mesa 0.8.7 cria o gerador do modelo com `random.Random(None)`, que é iniciado pelo sistema operacional a cada execução.

A tabela traz o menor e o maior valor do ABM_Epidemic em cinco execuções do programa (`repetibilidade_abm_epidemic.json` e `repetibilidade_abm_epidemic_execucao2.json` a `execucao5.json`).

| Quantidade | Condição A | Condição B | Condição C |
|---|---|---|---|
| *Seeds* com as 10 execuções idênticas | 7 | 7 | 0 |
| Séries distintas em 300 execuções | 105 a 115 | 107 a 113 | 300 |
| Amplitude máxima do pico | 1 | 1 | 1 a 2 |
| Amplitude máxima do passo do pico | 10 a 11 | 10 a 11 | 16 a 19 |
| Parcela da variância dentro da *seed* | 0,24 a 0,30 | 0,24 a 0,32 | 0,88 a 0,90 |

Na condição C do COVID-Agent-Based-Model, as duas execuções do programa (`repetibilidade_covid_abm.json` e `repetibilidade_covid_abm_execucao2.json`) dão 300 séries distintas, amplitude máxima do pico de 21 e de 25, e parcela da variância dentro da *seed* de 0,60 e de 0,65.

## Adaptações

- Os limites de busca e a lista de parâmetros mudam por simulador (arquivos de `adaptadores/`).
- No COVID-Agent-Based-Model e no ABM_Epidemic, a *seed* é passada por uma subclasse de três linhas (`ComSeed`), porque o construtor não a recebe.
- No COVID-Agent-Based-Model, os parâmetros são escritos no dicionário `model_params.parameters` antes da construção do modelo, e a série tem 91 pontos.
- O teste V03 lê `model.steps` no Mesa 3 e `model.time` no ramo principal.
