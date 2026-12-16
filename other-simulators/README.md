# Checks of the paper applied to other simulators

This folder contains only our own code and results. The third-party code is cloned and run in `$CACHE/` and is not copied here.

## Content

- `00-protocol-fixed-before-the-results.md` and `01-protocol-addendum.md`: criteria and rules fixed before the runs.
- `common/ga_common.py`: the genetic algorithm of `eclesiasim/ga_calibration.py`, with the bounds and the simulation received from an adapter.
- `adapters/`: one file per simulator, with the parameters, the search bounds and the function that runs one simulation.
- `tests/`: the property tests in pytest, one file per simulator.
- `repeatability.py`, `recovery.py`, `effects.py`: programs of the checks.
- `results/`: outputs of the tests (text), tables (CSV) and summaries (JSON).

## Simulators and versions

| Simulator | Source | Version | Environment |
|---|---|---|---|
| Virus on Network | https://github.com/mesa/mesa, `mesa/examples/basic/virus_on_network` | Mesa 3.5.4 (`ff4951c`) and main branch (`38235d1`) | Python 3.13.12, `venv-mesa` and `venv-mesa-main` |
| COVID-Agent-Based-Model | https://github.com/DemetersSon83/COVID-Agent-Based-Model | `ca657ed`, with `mesa_SIR` 0.0.3 (PyPI) | Python 3.12.9, Mesa 0.8.7, `venv-covid` |
| ABM_Epidemic | https://github.com/willyrv/ABM_Epidemic | `aa56af4` | Python 3.12.9, Mesa 0.8.7, `venv-epidemic` |
| EclesiaSim (control) | https://github.com/rodrigo-rac2/EclesiaSim | tag `original-version` (`1d8fb91`), also tagged `versao-original` | Python 3.13.12, Mesa 3.1.2, `venv-eclesiasim` |

The complete package lists are in `results/environment_*.txt`.

## Preparation

```bash
C=~/eclesiasim-other-simulators   # working folder, outside the repository; the ECLESIASIM_CACHE variable can point to another one
mkdir -p $C/repos $C/results && cd $C
git clone https://github.com/mesa/mesa.git repos/mesa && git -C repos/mesa checkout 38235d103ef2fe8ff97c3cf700b1396632dc0823
git clone https://github.com/DemetersSon83/COVID-Agent-Based-Model.git repos/covid-abm && git -C repos/covid-abm checkout ca657ed9c9a69c5d70bc1d779a92fb355d648d54
git clone https://github.com/willyrv/ABM_Epidemic.git repos/abm-epidemic && git -C repos/abm-epidemic checkout aa56af4c7e2277f344191765c428a1400f707e16
# original version of EclesiaSim, written with the English names (only names, messages and comments change)
mkdir original-pt && git -C <EclesiaSim clone> archive original-version eclesiasim | tar -x -C original-pt
python <EclesiaSim clone>/tools/translate_model_source.py original-pt/eclesiasim eclesiasim-original-version/eclesiasim

uv venv -p 3.13 venv-mesa && uv pip install -p venv-mesa/bin/python mesa==3.5.4 networkx deap==1.4.3 pytest pandas numpy
uv venv -p 3.13 venv-mesa-main && uv pip install -p venv-mesa-main/bin/python -e repos/mesa networkx deap==1.4.3 pytest pandas pyarrow
uv venv -p 3.12 venv-covid && uv pip install -p venv-covid/bin/python mesa==0.8.7 mesa_SIR matplotlib deap==1.4.3 pytest "setuptools<81"
uv venv -p 3.12 venv-epidemic && uv pip install -p venv-epidemic/bin/python mesa==0.8.7 deap==1.4.3 pytest "setuptools<81"
uv venv -p 3.13 venv-eclesiasim && uv pip install -p venv-eclesiasim/bin/python mesa==3.1.2 networkx==2.8.8 numpy==2.3.3 pandas==2.3.3 deap==1.4.3

uv venv -p 3.12 venv-epidemic-mesa1 && uv pip install -p venv-epidemic-mesa1/bin/python mesa==1.2.1 pytest "setuptools<81"

# copy of ABM_Epidemic with the one-line correction, used only to measure the effect of the defect
mkdir -p repos-corrected && cp -R repos/abm-epidemic repos-corrected/abm-epidemic
sed -i '' 's/1 - p\*\*len(infecteds)/1 - (1 - p)**len(infecteds)/' repos-corrected/abm-epidemic/ABM_epidemic_model/model.py
```

## Running

The commands are run from this folder, with `export PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg` and `R=$C/results`. The results were written to `$R` and copied afterwards to `results/`. Creating a file named `STOP` in `$C` interrupts the programs before the next stage.

```bash
# 1. Property tests
$C/venv-mesa/bin/python -m pytest -p no:cacheprovider tests/test_mesa_virus.py -v -s --tb=line > $R/tests_mesa_virus_3.5.4.txt
MESA_SOURCE=$C/repos/mesa $C/venv-mesa-main/bin/python -m pytest -p no:cacheprovider tests/test_mesa_virus.py -v -s --tb=line > $R/tests_mesa_virus_main_38235d1.txt
$C/venv-covid/bin/python -m pytest -p no:cacheprovider tests/test_covid_abm.py -v -s --tb=short > $R/tests_covid_abm.txt
$C/venv-epidemic/bin/python -m pytest -p no:cacheprovider tests/test_abm_epidemic.py -v -s --tb=short > $R/tests_abm_epidemic_run1.txt   # repeated in run2 and run3
$C/venv-epidemic-mesa1/bin/python -m pytest -p no:cacheprovider tests/test_abm_epidemic.py -v -s --tb=line > $R/tests_abm_epidemic_mesa_1.2.1.txt   # same battery with Mesa 1.2.1

# 2. Repeatability
$C/venv-mesa/bin/python repeatability.py --sim mesa_virus --output $R
VIRUS_NUM_NODES=1000 $C/venv-mesa/bin/python repeatability.py --sim mesa_virus --output $R
MESA_SOURCE=$C/repos/mesa $C/venv-mesa-main/bin/python repeatability.py --sim mesa_virus --output $R
MESA_SOURCE=$C/repos/mesa VIRUS_NUM_NODES=1000 $C/venv-mesa-main/bin/python repeatability.py --sim mesa_virus --output $R
$C/venv-covid/bin/python repeatability.py --sim covid_abm --output $R   # repeated in run2 (only the JSON)
$C/venv-epidemic/bin/python repeatability.py --sim abm_epidemic --output $R   # repeated in run2 to run5 (only the JSON)

# 3. Parameter recovery (4 processes)
$C/venv-eclesiasim/bin/python recovery.py --sim eclesiasim_original --output $R   # control: reproduces Table 2 of the paper
$C/venv-mesa/bin/python recovery.py --sim mesa_virus --output $R
VIRUS_NUM_NODES=1000 $C/venv-mesa/bin/python recovery.py --sim mesa_virus --output $R
$C/venv-covid/bin/python recovery.py --sim covid_abm --output $R
$C/venv-epidemic/bin/python recovery.py --sim abm_epidemic --output $R

# 4. Effect of the findings on the output
$C/venv-epidemic/bin/python effects.py --sim abm_epidemic --output $R
ABM_EPIDEMIC_REPO=$C/repos-corrected/abm-epidemic $C/venv-epidemic/bin/python effects.py --sim abm_epidemic --output $R
$C/venv-covid/bin/python effects.py --sim covid_abm --output $R
```

## How to read the results

- Distinct series (`distinct_series`): number of different series among the 300 runs of one condition. The *seed* is not part of the comparison, as in the programs of the paper.
- Share of the variance within the *seed* (`variance_share_within_seed`): sum of squares of the peak within the *seeds* divided by the total sum of squares. The value is between 0 and 1.
- Distinct series among the 30 *seeds* (`distinct_series_across_30_seeds`): the global generators return to the same state before each *seed*, and only the model *seed* changes. The value is 30 in the six files.
- Step of an event in `effects_*.json`: the statistics use only the runs in which the event occurred. The field `runs_in_which_it_occurred` holds that count, and the statistics are `null` when the event occurs in no run. In the corrected copy of ABM_Epidemic, the susceptibles do not reach zero in any of the 30 runs.

## Results that change from one run of the program to another

The results of Virus on Network and conditions A and B of COVID-Agent-Based-Model are the same in every run of the program. The results below are not.

- ABM_Epidemic, conditions A and B, and `effects_abm_epidemic*.json`. Mesa 0.8.7 keeps the agents of each grid cell in a set (`set`). The iteration order of a set of objects depends on the memory address of each object, and the model draws the infection of the susceptibles in that order. The program fixes the model *seed* and the global generators, and the order still changes. With Mesa 1.2.1, which keeps the agents in lists, the same *seed* reproduces the run (`tests_abm_epidemic_mesa_1.2.1.txt`).
- ABM_Epidemic and COVID-Agent-Based-Model, condition C. Without the *seed* argument, Mesa 0.8.7 creates the generator of the model with `random.Random(None)`, which is seeded by the operating system at each run.

The table gives the smallest and the largest value of ABM_Epidemic in five runs of the program (`repeatability_abm_epidemic.json` and `repeatability_abm_epidemic_run2.json` to `run5.json`).

| Quantity | Condition A | Condition B | Condition C |
|---|---|---|---|
| *Seeds* with the 10 runs identical | 7 | 7 | 0 |
| Distinct series in 300 runs | 105 to 115 | 107 to 113 | 300 |
| Maximum range of the peak | 1 | 1 | 1 to 2 |
| Maximum range of the step of the peak | 10 to 11 | 10 to 11 | 16 to 19 |
| Share of the variance within the *seed* | 0.24 to 0.30 | 0.24 to 0.32 | 0.88 to 0.90 |

In condition C of COVID-Agent-Based-Model, the two runs of the program (`repeatability_covid_abm.json` and `repeatability_covid_abm_run2.json`) give 300 distinct series, a maximum range of the peak of 21 and of 25, and a share of the variance within the *seed* of 0.60 and of 0.65.

## Adaptations

- The search bounds and the list of parameters change per simulator (files of `adapters/`).
- In COVID-Agent-Based-Model and in ABM_Epidemic, the *seed* is passed by a three-line subclass (`WithSeed`), because the constructor does not take it.
- In COVID-Agent-Based-Model, the parameters are written to the `model_params.parameters` dictionary before the model is built, and the series has 91 points.
- Test V03 reads `model.steps` in Mesa 3 and `model.time` in the main branch.

## Translation of the stored results

The files of `results/` were produced before the repository was translated, and no simulation was run again. `tools/convert_results.py` replaced the Portuguese names of files, columns, keys, test names and text values, and every number kept the exact characters it had. [`RENAMES.md`](../RENAMES.md) lists the names. The test outputs in `results/tests_*.txt` are the stored runs with the names replaced. The title lines of the failure reports were centred again for the new names.
