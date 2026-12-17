# EclesiaSim experiments

This folder gathers the programs, the corrections and the simulation data of EclesiaSim. All the data are simulation outputs and involve no people.

## Versions of the code

- Original version: tag `original-version` (commit `1d8fb91`). The older tag `versao-original` points to the same commit.
- Corrected version: branch `main`. The two corrections are in `verification/corrections/`.

The original version keeps its Portuguese names. The programs of this folder call the model by its English names, so the original code goes through `tools/translate_model_source.py` before they run on it. The tool changes only names, messages and comments.

## Environment

Python 3.13.12, Mesa 3.1.2, NetworkX 2.8.8, DEAP 1.4.3, pandas 2.3.3 and NumPy 2.3.3. The complete list is in `pip-freeze-versions.txt`.

```bash
python3.13 -m venv venv
venv/bin/pip install -r experiments/scripts/requirements-utf8.txt pytest
```

## Verification tests

```bash
venv/bin/python -m pytest tests
```

The corrected version passes the ten tests. The original version passes six and fails tests 2, 3, 4 and 9.

## How to repeat the experiments

The experiments of `results/` were made with the original version. To repeat them, the original code is copied to a separate folder and written with the English names.

```bash
git worktree add ../eclesiasim-original original-version
python tools/translate_model_source.py ../eclesiasim-original/eclesiasim ../eclesiasim-original-en/eclesiasim
cd experiments/scripts
COD=../../../eclesiasim-original-en/eclesiasim
OUT=../results
python 00_verification.py --code $COD --output $OUT/00_verification.json
python 01_base.py         --code $COD --output $OUT
python 02_sensitivity.py  --code $COD --output $OUT
python 03_calibration.py  --code $COD --output $OUT --target linear
python 03_calibration.py  --code $COD --output $OUT --target synthetic --base-summary $OUT/01_base_summary_by_step.csv
python 04_noise_floor.py  --code $COD --base-summary $OUT/01_base_summary_by_step.csv --output $OUT/04_noise_floor.json
```

## Results of the corrected version

The folder `results-corrected/` holds the same experiments on the corrected version (commit `36cedb1`, the code of `main` before the test suite was extended). The reference run, the sensitivity analysis and the parameter recovery reported in the paper come from these files. The folder `results/` keeps the outputs of the original version, which the paper uses to measure the effect of the two defects.

```bash
cd experiments/scripts
COD=../../eclesiasim
OUT=../results-corrected
python 01_base.py         --code $COD --output $OUT
python 02_sensitivity.py  --code $COD --output $OUT
python 03_calibration.py  --code $COD --output $OUT --target linear
python 03_calibration.py  --code $COD --output $OUT --target synthetic --base-summary $OUT/01_base_summary_by_step.csv
python 04_noise_floor.py  --code $COD --base-summary $OUT/01_base_summary_by_step.csv --output $OUT/04_noise_floor.json
```

| Indicator, 30 seeds | Original version | Corrected version |
|---|---|---|
| Mean peak of active members | 311.8 | 301.6 |
| Active members at step 119 | 159.0 | 157.2 |
| `tau` found by the calibration (true value 12) | 30 to 54 | 31 to 35 |

`00_verification.py` also runs on the corrected version, with `--code` pointing at the folder `eclesiasim` of this repository. The output goes to a file of its own, so that the stored result of the original version is kept.

```bash
python 00_verification.py --code ../../eclesiasim --output /tmp/00_verification_corrected.json
```

| Key of the output | Original version | Corrected version |
|---|---|---|
| `sweeps_per_step_call_(5_first_calls)` | 2, 1, 1, 1, 1 | 1, 1, 1, 1, 1 |
| `model.steps_after_5_calls` | 6 | 5 |
| `simulator.time_after_5_calls` | 1 | `null` (the corrected model has no simulator) |
| `model_seed_alone_reproduces` | `false` | `true` |

The comparison between the variants of the code is in `verification/`.

```bash
cd experiments/verification
sh scripts/00_build_variants.sh ../../../eclesiasim-original-en variants
cd scripts
for V in O P S PS PSA; do
  python 10_run_variant.py --code ../variants/$V/eclesiasim --label $V --output ../results
done
python 20_analysis.py --results ../results
```

There are five variants: O (original), P (one step per call), S (*seed* passed to the network), PS (both corrections) and PSA (PS with a shuffled activation order).

The program `scripts/06_check_paper_numbers.py` recomputes the published numbers from the raw files.

```bash
python 06_check_paper_numbers.py ../results ../verification/results
```

## Result files

| File | Content |
|---|---|
| `results/01_base_*` | Reference run, 30 *seeds*, 120 points |
| `results/02_sensitivity_*` | Sensitivity analysis, one parameter at a time, 300 simulations |
| `results/03_ga_linear_*` | Calibration against the straight line from 40 to 600 members |
| `results/03_ga_synthetic_*` and `04_noise_floor.json` | Recovery of known parameters |
| `verification/results/tests_by_variant.csv` | Result of the ten tests in each variant |
| `verification/results/base_*`, `repeatability_*` and `fitness_*` | Series, repeatability and fitness function in each variant |
| `verification/results/comparison_summary.json` | Comparisons between the variants |

In the files, the column `seed` holds the *seed* of the simulation.

## Translation of the stored results

The files of `results/` and `verification/results/` were produced before the repository was translated. No simulation was run again. `tools/convert_results.py` replaced the Portuguese names of files, columns, keys and text values, and every number kept the exact characters it had. `tools/numeric_fingerprint.py` and `tools/compare_fingerprints.py` check this, and [`RENAMES.md`](../RENAMES.md) lists the names. The five figures were drawn again from the stored CSV files with English labels (`scripts/05_figures.py` and `verification/scripts/20_analysis.py`).
