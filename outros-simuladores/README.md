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
$C/venv-covid/bin/python repetibilidade.py --sim covid_abm --saida $R
$C/venv-epidemic/bin/python repetibilidade.py --sim abm_epidemic --saida $R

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

## Adaptações

- Os limites de busca e a lista de parâmetros mudam por simulador (arquivos de `adaptadores/`).
- No COVID-Agent-Based-Model e no ABM_Epidemic, a *seed* é passada por uma subclasse de três linhas (`ComSeed`), porque o construtor não a recebe.
- No COVID-Agent-Based-Model, os parâmetros são escritos no dicionário `model_params.parameters` antes da construção do modelo, e a série tem 91 pontos.
- O teste V03 lê `model.steps` no Mesa 3 e `model.time` no ramo principal.
