# Renames: Portuguese to English

This file lists every name that changed when the repository was translated to English. The left column is the name before the translation (commit `804ec5c`), and the right column is the name now.

The column "Paper" marks with **yes** the names most likely cited in a paper: model parameters, model states, variant and test names, the folder `outros-simuladores` and the tag.

Names that did not change are not listed. Among them: the mathematical symbols `beta`, `tau` and `delta`, the argument `seed`, the class `EclesiaSimModel`, the variant labels `O`, `P`, `S`, `PS` and `PSA`, the test identifiers `T1` to `T10`, the folders `eclesiasim/`, `tests/` and `scripts/`, the column `t` and the parameter names of the three other simulators.

The tables of sections 2.3, 4.1 and 6 are the ones used by `tools/convert_results.py`, and section 3 is the one used by `tools/translate_model_source.py`. Both read the file `tools/renames.py`.

Where to look: the tag is in section 1, folders and files in section 2, model parameters and states in section 3, test identifiers and names in section 4, command-line arguments in section 5, CSV columns and JSON keys in section 6.

## 1. Tag

The old tag is kept. Both tags point to commit `1d8fb91`.

| Old | New | Paper |
|---|---|---|
| `versao-original` | `original-version` | **yes** |

## 2. Folders and files

### 2.1 Folders

| Old | New | Paper |
|---|---|---|
| `experimentos/` | `experiments/` |  |
| `experimentos/resultados/` | `experiments/results/` |  |
| `experimentos/verificacao/` | `experiments/verification/` |  |
| `experimentos/verificacao/correcoes/` | `experiments/verification/corrections/` |  |
| `experimentos/verificacao/resultados/` | `experiments/verification/results/` |  |
| `outros-simuladores/` | `other-simulators/` | **yes** |
| `outros-simuladores/adaptadores/` | `other-simulators/adapters/` |  |
| `outros-simuladores/comum/` | `other-simulators/common/` |  |
| `outros-simuladores/testes/` | `other-simulators/tests/` |  |
| `outros-simuladores/resultados/` | `other-simulators/results/` |  |

### 2.2 Source, document and patch files

| Old | New | Paper |
|---|---|---|
| `eclesiasim/agentes.py` | `eclesiasim/agents.py` | **yes** |
| `eclesiasim/calibracao_ga.py` | `eclesiasim/ga_calibration.py` | **yes** |
| `eclesiasim/docs/agentes.md` | `eclesiasim/docs/agents.md` |  |
| `eclesiasim/docs/calibracao.md` | `eclesiasim/docs/calibration.md` |  |
| `eclesiasim/docs/modelo.md` | `eclesiasim/docs/model.md` |  |
| `eclesiasim/modelo.py` | `eclesiasim/model.py` | **yes** |
| `experimentos/README.md` | `experiments/README.md` |  |
| `experimentos/scripts/00_verificacao.py` | `experiments/scripts/00_verification.py` |  |
| `experimentos/scripts/01_base.py` | `experiments/scripts/01_base.py` |  |
| `experimentos/scripts/02_sensibilidade.py` | `experiments/scripts/02_sensitivity.py` |  |
| `experimentos/scripts/03_calibracao.py` | `experiments/scripts/03_calibration.py` |  |
| `experimentos/scripts/04_piso_ruido.py` | `experiments/scripts/04_noise_floor.py` |  |
| `experimentos/scripts/05_figuras.py` | `experiments/scripts/05_figures.py` |  |
| `experimentos/scripts/06_confere_numeros_do_artigo.py` | `experiments/scripts/06_check_paper_numbers.py` | **yes** |
| `experimentos/scripts/common.py` | `experiments/scripts/common.py` |  |
| `experimentos/scripts/requirements-utf8.txt` | `experiments/scripts/requirements-utf8.txt` |  |
| `experimentos/verificacao/correcoes/PSA_passo_semente_ordem_aleatoria.diff` | `experiments/verification/corrections/PSA_step_seed_random_order.diff` |  |
| `experimentos/verificacao/correcoes/PS_passo_e_semente.diff` | `experiments/verification/corrections/PS_step_and_seed.diff` |  |
| `experimentos/verificacao/correcoes/P_passo_unico.diff` | `experiments/verification/corrections/P_single_step.diff` |  |
| `experimentos/verificacao/correcoes/S_semente_na_rede.diff` | `experiments/verification/corrections/S_seed_in_network.diff` |  |
| `experimentos/verificacao/scripts/00_montar_variantes.sh` | `experiments/verification/scripts/00_build_variants.sh` |  |
| `experimentos/verificacao/scripts/10_executar_variante.py` | `experiments/verification/scripts/10_run_variant.py` |  |
| `experimentos/verificacao/scripts/20_analise.py` | `experiments/verification/scripts/20_analysis.py` |  |
| `experimentos/versoes-pip-freeze.txt` | `experiments/pip-freeze-versions.txt` |  |
| `outros-simuladores/00-protocolo-fixado-antes-dos-resultados.md` | `other-simulators/00-protocol-fixed-before-the-results.md` | **yes** |
| `outros-simuladores/01-adendo-ao-protocolo.md` | `other-simulators/01-protocol-addendum.md` | **yes** |
| `outros-simuladores/README.md` | `other-simulators/README.md` |  |
| `outros-simuladores/adaptadores/__init__.py` | `other-simulators/adapters/__init__.py` |  |
| `outros-simuladores/adaptadores/abm_epidemic.py` | `other-simulators/adapters/abm_epidemic.py` |  |
| `outros-simuladores/adaptadores/base.py` | `other-simulators/adapters/base.py` |  |
| `outros-simuladores/adaptadores/covid_abm.py` | `other-simulators/adapters/covid_abm.py` |  |
| `outros-simuladores/adaptadores/eclesiasim_original.py` | `other-simulators/adapters/eclesiasim_original.py` |  |
| `outros-simuladores/adaptadores/mesa_virus.py` | `other-simulators/adapters/mesa_virus.py` |  |
| `outros-simuladores/comum/ga_comum.py` | `other-simulators/common/ga_common.py` |  |
| `outros-simuladores/efeitos.py` | `other-simulators/effects.py` |  |
| `outros-simuladores/recuperacao.py` | `other-simulators/recovery.py` |  |
| `outros-simuladores/repetibilidade.py` | `other-simulators/repeatability.py` |  |
| `outros-simuladores/testes/conftest.py` | `other-simulators/tests/conftest.py` |  |
| `outros-simuladores/testes/test_abm_epidemic.py` | `other-simulators/tests/test_abm_epidemic.py` |  |
| `outros-simuladores/testes/test_covid_abm.py` | `other-simulators/tests/test_covid_abm.py` |  |
| `outros-simuladores/testes/test_mesa_virus.py` | `other-simulators/tests/test_mesa_virus.py` |  |
| `tests/test_verificacao.py` | `tests/test_verification.py` | **yes** |

New files: `RENAMES.md` and the folder `tools/` (`renames.py`, `convert_results.py`, `translate_model_source.py`, `numeric_fingerprint.py`, `compare_fingerprints.py`).

### 2.3 Result files

Parts of the file names, in the three result folders:

| Old part | New part |
|---|---|
| `figura_efeito_dos_defeitos` | `figure_effect_of_defects` |
| `indicadores_por_semente` | `indicators_by_seed` |
| `indicadores_resumo` | `indicators_summary` |
| `resumo_por_passo` | `summary_by_step` |
| `resumo_comparacoes` | `comparison_summary` |
| `testes_por_variante` | `tests_by_variant` |
| `piso_ruido` | `noise_floor` |
| `verificacao` | `verification` |
| `sensibilidade` | `sensitivity` |
| `convergencia` | `convergence` |
| `repetibilidade` | `repeatability` |
| `recuperacao` | `recovery` |
| `corrigido` | `corrected` |
| `sintetico` | `synthetic` |
| `melhores` | `best` |
| `ambiente` | `environment` |
| `variante` | `variant` |
| `aptidao` | `fitness` |
| `efeitos` | `effects` |
| `execucao` | `run` |
| `curvas` | `curves` |
| `resumo` | `summary` |
| `testes` | `tests` |
| `bruto` | `raw` |
| `alvo` | `target` |

Every result file:

| Old | New |
|---|---|
| `experimentos/resultados/00_verificacao.json` | `experiments/results/00_verification.json` |
| `experimentos/resultados/01_base.png` | `experiments/results/01_base.png` |
| `experimentos/resultados/01_base_bruto.csv` | `experiments/results/01_base_raw.csv` |
| `experimentos/resultados/01_base_indicadores_por_semente.csv` | `experiments/results/01_base_indicators_by_seed.csv` |
| `experimentos/resultados/01_base_indicadores_resumo.csv` | `experiments/results/01_base_indicators_summary.csv` |
| `experimentos/resultados/01_base_resumo_por_passo.csv` | `experiments/results/01_base_summary_by_step.csv` |
| `experimentos/resultados/02_sensibilidade.png` | `experiments/results/02_sensitivity.png` |
| `experimentos/resultados/02_sensibilidade_bruto.csv` | `experiments/results/02_sensitivity_raw.csv` |
| `experimentos/resultados/02_sensibilidade_resumo.csv` | `experiments/results/02_sensitivity_summary.csv` |
| `experimentos/resultados/03_ga_linear.png` | `experiments/results/03_ga_linear.png` |
| `experimentos/resultados/03_ga_linear_convergencia.csv` | `experiments/results/03_ga_linear_convergence.csv` |
| `experimentos/resultados/03_ga_linear_curvas.csv` | `experiments/results/03_ga_linear_curves.csv` |
| `experimentos/resultados/03_ga_linear_melhores.csv` | `experiments/results/03_ga_linear_best.csv` |
| `experimentos/resultados/03_ga_sintetico.png` | `experiments/results/03_ga_synthetic.png` |
| `experimentos/resultados/03_ga_sintetico_convergencia.csv` | `experiments/results/03_ga_synthetic_convergence.csv` |
| `experimentos/resultados/03_ga_sintetico_curvas.csv` | `experiments/results/03_ga_synthetic_curves.csv` |
| `experimentos/resultados/03_ga_sintetico_melhores.csv` | `experiments/results/03_ga_synthetic_best.csv` |
| `experimentos/resultados/04_piso_ruido.json` | `experiments/results/04_noise_floor.json` |
| `experimentos/verificacao/resultados/ambiente.txt` | `experiments/verification/results/environment.txt` |
| `experimentos/verificacao/resultados/aptidao_O.csv` | `experiments/verification/results/fitness_O.csv` |
| `experimentos/verificacao/resultados/aptidao_P.csv` | `experiments/verification/results/fitness_P.csv` |
| `experimentos/verificacao/resultados/aptidao_PS.csv` | `experiments/verification/results/fitness_PS.csv` |
| `experimentos/verificacao/resultados/aptidao_PSA.csv` | `experiments/verification/results/fitness_PSA.csv` |
| `experimentos/verificacao/resultados/aptidao_S.csv` | `experiments/verification/results/fitness_S.csv` |
| `experimentos/verificacao/resultados/base_O.csv` | `experiments/verification/results/base_O.csv` |
| `experimentos/verificacao/resultados/base_P.csv` | `experiments/verification/results/base_P.csv` |
| `experimentos/verificacao/resultados/base_PS.csv` | `experiments/verification/results/base_PS.csv` |
| `experimentos/verificacao/resultados/base_PSA.csv` | `experiments/verification/results/base_PSA.csv` |
| `experimentos/verificacao/resultados/base_S.csv` | `experiments/verification/results/base_S.csv` |
| `experimentos/verificacao/resultados/figura_efeito_dos_defeitos.png` | `experiments/verification/results/figure_effect_of_defects.png` |
| `experimentos/verificacao/resultados/indicadores_por_semente.csv` | `experiments/verification/results/indicators_by_seed.csv` |
| `experimentos/verificacao/resultados/repetibilidade_O.csv` | `experiments/verification/results/repeatability_O.csv` |
| `experimentos/verificacao/resultados/repetibilidade_P.csv` | `experiments/verification/results/repeatability_P.csv` |
| `experimentos/verificacao/resultados/repetibilidade_PS.csv` | `experiments/verification/results/repeatability_PS.csv` |
| `experimentos/verificacao/resultados/repetibilidade_PSA.csv` | `experiments/verification/results/repeatability_PSA.csv` |
| `experimentos/verificacao/resultados/repetibilidade_S.csv` | `experiments/verification/results/repeatability_S.csv` |
| `experimentos/verificacao/resultados/resumo_comparacoes.json` | `experiments/verification/results/comparison_summary.json` |
| `experimentos/verificacao/resultados/testes_por_variante.csv` | `experiments/verification/results/tests_by_variant.csv` |
| `experimentos/verificacao/resultados/variante_O.json` | `experiments/verification/results/variant_O.json` |
| `experimentos/verificacao/resultados/variante_P.json` | `experiments/verification/results/variant_P.json` |
| `experimentos/verificacao/resultados/variante_PS.json` | `experiments/verification/results/variant_PS.json` |
| `experimentos/verificacao/resultados/variante_PSA.json` | `experiments/verification/results/variant_PSA.json` |
| `experimentos/verificacao/resultados/variante_S.json` | `experiments/verification/results/variant_S.json` |
| `outros-simuladores/resultados/ambiente_venv-covid.txt` | `other-simulators/results/environment_venv-covid.txt` |
| `outros-simuladores/resultados/ambiente_venv-eclesiasim.txt` | `other-simulators/results/environment_venv-eclesiasim.txt` |
| `outros-simuladores/resultados/ambiente_venv-epidemic.txt` | `other-simulators/results/environment_venv-epidemic.txt` |
| `outros-simuladores/resultados/ambiente_venv-mesa-main.txt` | `other-simulators/results/environment_venv-mesa-main.txt` |
| `outros-simuladores/resultados/ambiente_venv-mesa.txt` | `other-simulators/results/environment_venv-mesa.txt` |
| `outros-simuladores/resultados/efeitos_abm_epidemic.json` | `other-simulators/results/effects_abm_epidemic.json` |
| `outros-simuladores/resultados/efeitos_abm_epidemic_corrigido.json` | `other-simulators/results/effects_abm_epidemic_corrected.json` |
| `outros-simuladores/resultados/efeitos_covid_abm.json` | `other-simulators/results/effects_covid_abm.json` |
| `outros-simuladores/resultados/log_efeitos_abm_epidemic.txt` | `other-simulators/results/log_effects_abm_epidemic.txt` |
| `outros-simuladores/resultados/log_efeitos_abm_epidemic_corrigido.txt` | `other-simulators/results/log_effects_abm_epidemic_corrected.txt` |
| `outros-simuladores/resultados/log_efeitos_covid_abm.txt` | `other-simulators/results/log_effects_covid_abm.txt` |
| `outros-simuladores/resultados/log_recuperacao_abm_epidemic.txt` | `other-simulators/results/log_recovery_abm_epidemic.txt` |
| `outros-simuladores/resultados/log_recuperacao_covid_abm.txt` | `other-simulators/results/log_recovery_covid_abm.txt` |
| `outros-simuladores/resultados/log_recuperacao_mesa_virus.txt` | `other-simulators/results/log_recovery_mesa_virus.txt` |
| `outros-simuladores/resultados/log_recuperacao_mesa_virus_n1000.txt` | `other-simulators/results/log_recovery_mesa_virus_n1000.txt` |
| `outros-simuladores/resultados/log_repetibilidade_abm_epidemic.txt` | `other-simulators/results/log_repeatability_abm_epidemic.txt` |
| `outros-simuladores/resultados/log_repetibilidade_covid_abm.txt` | `other-simulators/results/log_repeatability_covid_abm.txt` |
| `outros-simuladores/resultados/log_repetibilidade_mesa_virus.txt` | `other-simulators/results/log_repeatability_mesa_virus.txt` |
| `outros-simuladores/resultados/log_repetibilidade_mesa_virus_main.txt` | `other-simulators/results/log_repeatability_mesa_virus_main.txt` |
| `outros-simuladores/resultados/log_repetibilidade_mesa_virus_n1000.txt` | `other-simulators/results/log_repeatability_mesa_virus_n1000.txt` |
| `outros-simuladores/resultados/log_repetibilidade_mesa_virus_n1000_main.txt` | `other-simulators/results/log_repeatability_mesa_virus_n1000_main.txt` |
| `outros-simuladores/resultados/recuperacao_abm_epidemic_alvo.csv` | `other-simulators/results/recovery_abm_epidemic_target.csv` |
| `outros-simuladores/resultados/recuperacao_abm_epidemic_convergencia.csv` | `other-simulators/results/recovery_abm_epidemic_convergence.csv` |
| `outros-simuladores/resultados/recuperacao_abm_epidemic_melhores.csv` | `other-simulators/results/recovery_abm_epidemic_best.csv` |
| `outros-simuladores/resultados/recuperacao_abm_epidemic_resumo.json` | `other-simulators/results/recovery_abm_epidemic_summary.json` |
| `outros-simuladores/resultados/recuperacao_covid_abm_alvo.csv` | `other-simulators/results/recovery_covid_abm_target.csv` |
| `outros-simuladores/resultados/recuperacao_covid_abm_convergencia.csv` | `other-simulators/results/recovery_covid_abm_convergence.csv` |
| `outros-simuladores/resultados/recuperacao_covid_abm_melhores.csv` | `other-simulators/results/recovery_covid_abm_best.csv` |
| `outros-simuladores/resultados/recuperacao_covid_abm_resumo.json` | `other-simulators/results/recovery_covid_abm_summary.json` |
| `outros-simuladores/resultados/recuperacao_eclesiasim_original_alvo.csv` | `other-simulators/results/recovery_eclesiasim_original_target.csv` |
| `outros-simuladores/resultados/recuperacao_eclesiasim_original_convergencia.csv` | `other-simulators/results/recovery_eclesiasim_original_convergence.csv` |
| `outros-simuladores/resultados/recuperacao_eclesiasim_original_melhores.csv` | `other-simulators/results/recovery_eclesiasim_original_best.csv` |
| `outros-simuladores/resultados/recuperacao_eclesiasim_original_resumo.json` | `other-simulators/results/recovery_eclesiasim_original_summary.json` |
| `outros-simuladores/resultados/recuperacao_mesa_virus_alvo.csv` | `other-simulators/results/recovery_mesa_virus_target.csv` |
| `outros-simuladores/resultados/recuperacao_mesa_virus_convergencia.csv` | `other-simulators/results/recovery_mesa_virus_convergence.csv` |
| `outros-simuladores/resultados/recuperacao_mesa_virus_melhores.csv` | `other-simulators/results/recovery_mesa_virus_best.csv` |
| `outros-simuladores/resultados/recuperacao_mesa_virus_n1000_alvo.csv` | `other-simulators/results/recovery_mesa_virus_n1000_target.csv` |
| `outros-simuladores/resultados/recuperacao_mesa_virus_n1000_convergencia.csv` | `other-simulators/results/recovery_mesa_virus_n1000_convergence.csv` |
| `outros-simuladores/resultados/recuperacao_mesa_virus_n1000_melhores.csv` | `other-simulators/results/recovery_mesa_virus_n1000_best.csv` |
| `outros-simuladores/resultados/recuperacao_mesa_virus_n1000_resumo.json` | `other-simulators/results/recovery_mesa_virus_n1000_summary.json` |
| `outros-simuladores/resultados/recuperacao_mesa_virus_resumo.json` | `other-simulators/results/recovery_mesa_virus_summary.json` |
| `outros-simuladores/resultados/repetibilidade_abm_epidemic.csv` | `other-simulators/results/repeatability_abm_epidemic.csv` |
| `outros-simuladores/resultados/repetibilidade_abm_epidemic.json` | `other-simulators/results/repeatability_abm_epidemic.json` |
| `outros-simuladores/resultados/repetibilidade_abm_epidemic_execucao2.json` | `other-simulators/results/repeatability_abm_epidemic_run2.json` |
| `outros-simuladores/resultados/repetibilidade_abm_epidemic_execucao3.json` | `other-simulators/results/repeatability_abm_epidemic_run3.json` |
| `outros-simuladores/resultados/repetibilidade_abm_epidemic_execucao4.json` | `other-simulators/results/repeatability_abm_epidemic_run4.json` |
| `outros-simuladores/resultados/repetibilidade_abm_epidemic_execucao5.json` | `other-simulators/results/repeatability_abm_epidemic_run5.json` |
| `outros-simuladores/resultados/repetibilidade_covid_abm.csv` | `other-simulators/results/repeatability_covid_abm.csv` |
| `outros-simuladores/resultados/repetibilidade_covid_abm.json` | `other-simulators/results/repeatability_covid_abm.json` |
| `outros-simuladores/resultados/repetibilidade_covid_abm_execucao2.json` | `other-simulators/results/repeatability_covid_abm_run2.json` |
| `outros-simuladores/resultados/repetibilidade_mesa_virus.csv` | `other-simulators/results/repeatability_mesa_virus.csv` |
| `outros-simuladores/resultados/repetibilidade_mesa_virus.json` | `other-simulators/results/repeatability_mesa_virus.json` |
| `outros-simuladores/resultados/repetibilidade_mesa_virus_main.csv` | `other-simulators/results/repeatability_mesa_virus_main.csv` |
| `outros-simuladores/resultados/repetibilidade_mesa_virus_main.json` | `other-simulators/results/repeatability_mesa_virus_main.json` |
| `outros-simuladores/resultados/repetibilidade_mesa_virus_n1000.csv` | `other-simulators/results/repeatability_mesa_virus_n1000.csv` |
| `outros-simuladores/resultados/repetibilidade_mesa_virus_n1000.json` | `other-simulators/results/repeatability_mesa_virus_n1000.json` |
| `outros-simuladores/resultados/repetibilidade_mesa_virus_n1000_main.csv` | `other-simulators/results/repeatability_mesa_virus_n1000_main.csv` |
| `outros-simuladores/resultados/repetibilidade_mesa_virus_n1000_main.json` | `other-simulators/results/repeatability_mesa_virus_n1000_main.json` |
| `outros-simuladores/resultados/testes_abm_epidemic_execucao1.txt` | `other-simulators/results/tests_abm_epidemic_run1.txt` |
| `outros-simuladores/resultados/testes_abm_epidemic_execucao2.txt` | `other-simulators/results/tests_abm_epidemic_run2.txt` |
| `outros-simuladores/resultados/testes_abm_epidemic_execucao3.txt` | `other-simulators/results/tests_abm_epidemic_run3.txt` |
| `outros-simuladores/resultados/testes_abm_epidemic_mesa_1.2.1.txt` | `other-simulators/results/tests_abm_epidemic_mesa_1.2.1.txt` |
| `outros-simuladores/resultados/testes_covid_abm.txt` | `other-simulators/results/tests_covid_abm.txt` |
| `outros-simuladores/resultados/testes_mesa_virus_3.5.4.txt` | `other-simulators/results/tests_mesa_virus_3.5.4.txt` |
| `outros-simuladores/resultados/testes_mesa_virus_main_38235d1.txt` | `other-simulators/results/tests_mesa_virus_main_38235d1.txt` |

## 3. Model

### 3.1 Parameters of `EclesiaSimModel`

| Old | New | Paper |
|---|---|---|
| `num_agentes` | `num_agents` | **yes** |
| `topologia_rede` | `network_topology` | **yes** |
| `proporcao_inicial` | `initial_proportion` | **yes** |
| `p_saida` | `p_exit` | **yes** |
| `probabilidade_p` | `rewiring_probability` | **yes** |

Unchanged: `tau`, `delta`, `beta`, `seed`.

### 3.2 States and collected series

| Old | New | Paper |
|---|---|---|
| `NAO_CRENTE` | `NON_BELIEVER` | **yes** |
| `ENTUSIASTA` | `ENTHUSIAST` | **yes** |
| `DISCIPULO` | `DISCIPLE` | **yes** |
| `INATIVO` | `INACTIVE` | **yes** |
| `TOTAL_VERIFICADO` | `TOTAL_CHECKED` | **yes** |
| `MEMBRESIA` | `MEMBERSHIP` | **yes** |

`MEMBERSHIP` is the sum of `ENTHUSIAST` and `DISCIPLE`, computed by the experiment scripts.

### 3.3 Network topology values

| Old | New | Paper |
|---|---|---|
| `"pequeno-mundo"` | `"small-world"` | **yes** |
| `"estrela"` | `"star"` | **yes** |

### 3.4 Modules, classes, functions, attributes and constants

| Old | New | Paper |
|---|---|---|
| `agentes` | `agents` | **yes** |
| `modelo` | `model` | **yes** |
| `calibracao_ga` | `ga_calibration` | **yes** |
| `FielAgent` | `CongregantAgent` | **yes** |
| `fiel_agents` | `congregant_agents` |  |
| `estado_inicial` | `initial_state` |  |
| `estado` | `state` |  |
| `estados` | `states` |  |
| `tempo_entusiasta` | `enthusiast_time` | **yes** |
| `grau_conexao` | `connection_degree` |  |
| `atualizar_isolamento` | `update_isolation` |  |
| `vizinhos_ids` | `neighbor_ids` |  |
| `vizinho_id` | `neighbor_id` |  |
| `vizinho` | `neighbor` |  |
| `coletar_estoques` | `collect_stocks` |  |
| `NUM_PASSOS` | `NUM_STEPS` | **yes** |
| `SERIE_ALVO` | `TARGET_SERIES` | **yes** |
| `gerar_parametro_aleatorio` | `random_parameter` |  |
| `attr_psaida` | `attr_pexit` |  |
| `SIMULACAO_SEED` | `SIMULATION_SEED` | **yes** |
| `NUM_REPETICOES` | `NUM_REPLICATES` | **yes** |
| `calcular_rmse` | `compute_rmse` |  |
| `simulado` | `simulated` |  |
| `erros_quadrados` | `squared_errors` |  |
| `avaliar_fitness` | `evaluate_fitness` | **yes** |
| `psaida_float` | `pexit_float` |  |
| `psaida_final` | `pexit_final` |  |
| `dados_df` | `data_df` |  |
| `membresia_simulada` | `simulated_membership` |  |
| `melhor_solucao` | `best_solution` |  |
| `melhor_params` | `best_params` |  |
| `ordem` | `order` |  |

The printed messages and the two comments of the model source were translated too (table `MODEL_TEXT` of `tools/renames.py`).

## 4. Tests

### 4.1 The ten verification tests in the result files (`tests_by_variant.csv`, `variant_*.json`, `comparison_summary.json`)

| Old | New | Paper |
|---|---|---|
| `T1_conservacao_da_populacao` | `T1_population_conservation` | **yes** |
| `T2_uma_varredura_por_chamada_de_step` | `T2_one_sweep_per_step_call` | **yes** |
| `T3_contador_de_passos_igual_ao_numero_de_chamadas` | `T3_step_counter_equals_number_of_calls` | **yes** |
| `T4_semente_do_modelo_repete_a_execucao` | `T4_model_seed_reproduces_the_run` | **yes** |
| `T5_nenhuma_transicao_proibida` | `T5_no_forbidden_transition` | **yes** |
| `T6_degenerado_beta_zero_sem_conversao` | `T6_degenerate_beta_zero_no_conversion` | **yes** |
| `T7_extremo_p_saida_zero_sem_inativos` | `T7_extreme_p_exit_zero_no_inactive` | **yes** |
| `T8_extremo_sem_entusiastas_iniciais_nada_muda` | `T8_extreme_no_initial_enthusiasts_nothing_changes` | **yes** |
| `T9_entusiasmo_inicial_dura_tau_chamadas` | `T9_initial_enthusiasm_lasts_tau_calls` | **yes** |
| `T10_rede_estrela_executa_e_conserva` | `T10_star_network_runs_and_conserves` | **yes** |

| Old value | New value | Paper |
|---|---|---|
| `passou` | `passed` | **yes** |
| `FALHOU` | `FAILED` | **yes** |
| `aprovados` (row) | `tests_passed` |  |
| `6 de 10` | `6 of 10` |  |

### 4.2 Test functions of `tests/test_verification.py` (was `tests/test_verificacao.py`)

| Old | New | Paper |
|---|---|---|
| `test_t01_soma_dos_estados_igual_a_populacao` | `test_t01_state_counts_sum_to_population` | **yes** |
| `test_t02_cada_chamada_de_step_percorre_os_agentes_uma_vez` | `test_t02_each_step_call_visits_the_agents_once` | **yes** |
| `test_t03_contador_de_passos_igual_ao_numero_de_chamadas` | `test_t03_step_counter_equals_the_number_of_calls` | **yes** |
| `test_t04_seed_do_modelo_repete_a_execucao_com_outro_estado_global` | `test_t04_model_seed_reproduces_the_run_with_another_global_state` | **yes** |
| `test_t05_nenhuma_transicao_proibida` | `test_t05_no_forbidden_transition` | **yes** |
| `test_t06_degenerado_sem_conversao_os_nao_crentes_nao_mudam` | `test_t06_degenerate_no_conversion_non_believers_do_not_change` | **yes** |
| `test_t07_extremo_sem_saida_nao_ha_inativos` | `test_t07_extreme_no_exit_no_inactive` | **yes** |
| `test_t08_extremo_sem_entusiastas_iniciais_nada_muda` | `test_t08_extreme_no_initial_enthusiasts_nothing_changes` | **yes** |
| `test_t09_entusiasmo_inicial_dura_tau_chamadas` | `test_t09_initial_enthusiasm_lasts_tau_calls` | **yes** |
| `test_t10_rede_em_estrela_executa_e_conserva_a_populacao` | `test_t10_star_network_runs_and_conserves_the_population` | **yes** |

### 4.3 Test functions of `other-simulators/tests/` (was `outros-simuladores/testes/`)

`test_mesa_virus.py`:

| Old | New | Paper |
|---|---|---|
| `test_v01_soma_dos_estados_igual_a_populacao` | `test_v01_state_counts_sum_to_population` | **yes** |
| `test_v02_cada_chamada_de_step_percorre_os_agentes_uma_vez` | `test_v02_each_step_call_visits_the_agents_once` | **yes** |
| `test_v03_contador_de_passos_e_coletas_iguais_ao_numero_de_chamadas` | `test_v03_step_counter_and_collections_equal_the_number_of_calls` | **yes** |
| `test_v04_seed_do_modelo_repete_a_execucao_com_outro_estado_global` | `test_v04_model_seed_reproduces_the_run_with_another_global_state` | **yes** |
| `test_v04b_mesma_seed_e_mesmo_estado_global_repetem_e_seeds_diferentes_diferem` | `test_v04b_same_seed_and_same_global_state_reproduce_and_different_seeds_differ` | **yes** |
| `test_v05_nenhuma_transicao_proibida` | `test_v05_no_forbidden_transition` | **yes** |
| `test_v06_degenerado_sem_transmissao_os_infectados_nao_aumentam` | `test_v06_degenerate_no_transmission_infected_do_not_increase` | **yes** |
| `test_v07_extremo_sem_recuperacao_nao_ha_resistentes_nem_queda_de_infectados` | `test_v07_extreme_no_recovery_no_resistant_and_no_drop_in_infected` | **yes** |
| `test_v08_extremo_sem_surto_inicial_nada_muda` | `test_v08_extreme_no_initial_outbreak_nothing_changes` | **yes** |
| `test_v09_extremo_sem_ganho_de_resistencia_nao_ha_resistentes` | `test_v09_extreme_no_resistance_gain_no_resistant` | **yes** |
| `test_v10_surto_inicial_tem_o_tamanho_pedido` | `test_v10_initial_outbreak_has_the_requested_size` | **yes** |
| `test_v11_grau_medio_da_rede_igual_ao_parametro` | `test_v11_mean_network_degree_equals_the_parameter` | **yes** |

`test_covid_abm.py`:

| Old | New | Paper |
|---|---|---|
| `test_c01_soma_dos_estados_igual_a_populacao` | `test_c01_state_counts_sum_to_population` | **yes** |
| `test_c01b_soma_dos_estados_igual_a_populacao_com_reinfeccao` | `test_c01b_state_counts_sum_to_population_with_reinfection` | **yes** |
| `test_c02_cada_chamada_de_step_percorre_os_agentes_vivos_uma_vez` | `test_c02_each_step_call_visits_the_living_agents_once` | **yes** |
| `test_c03_contador_de_passos_e_coletas_iguais_ao_numero_de_chamadas` | `test_c03_step_counter_and_collections_equal_the_number_of_calls` | **yes** |
| `test_c04_seed_do_modelo_repete_a_execucao_com_outro_estado_global` | `test_c04_model_seed_reproduces_the_run_with_another_global_state` | **yes** |
| `test_c04b_mesma_seed_e_mesmo_estado_global_repetem` | `test_c04b_same_seed_and_same_global_state_reproduce` | **yes** |
| `test_c04c_sem_a_subclasse_o_estado_global_repete_a_execucao` | `test_c04c_without_the_subclass_the_global_state_reproduces_the_run` | **yes** |
| `test_c05_nenhuma_transicao_proibida` | `test_c05_no_forbidden_transition` | **yes** |
| `test_c06_degenerado_sem_transmissao_os_suscetiveis_nao_mudam` | `test_c06_degenerate_no_transmission_susceptibles_do_not_change` | **yes** |
| `test_c07_extremo_sem_letalidade_nao_ha_mortos` | `test_c07_extreme_no_lethality_no_dead` | **yes** |
| `test_c08_extremo_sem_infectados_iniciais_nada_muda` | `test_c08_extreme_no_initial_infected_nothing_changes` | **yes** |
| `test_c09_infeccao_inicial_dura_recovery_days_passos` | `test_c09_initial_infection_lasts_recovery_days_steps` | **yes** |
| `test_c10_proporcao_de_mortos_igual_a_death_rate` | `test_c10_proportion_of_dead_equals_death_rate` | **yes** |
| `test_c11_proporcao_inicial_de_infectados_igual_a_I0` | `test_c11_initial_proportion_of_infected_equals_I0` | **yes** |

`test_abm_epidemic.py`:

| Old | New | Paper |
|---|---|---|
| `test_e01_soma_dos_estados_igual_a_populacao` | `test_e01_state_counts_sum_to_population` | **yes** |
| `test_e02_cada_chamada_de_step_percorre_os_agentes_uma_vez` | `test_e02_each_step_call_visits_the_agents_once` | **yes** |
| `test_e03_contador_de_passos_e_coletas_iguais_ao_numero_de_chamadas` | `test_e03_step_counter_and_collections_equal_the_number_of_calls` | **yes** |
| `test_e04_seed_do_modelo_repete_a_execucao_com_outro_estado_global` | `test_e04_model_seed_reproduces_the_run_with_another_global_state` | **yes** |
| `test_e04b_seeds_diferentes_dao_series_diferentes` | `test_e04b_different_seeds_give_different_series` | **yes** |
| `test_e04c_o_construtor_aceita_seed` | `test_e04c_the_constructor_accepts_seed` | **yes** |
| `test_e05_nenhuma_transicao_proibida` | `test_e05_no_forbidden_transition` | **yes** |
| `test_e06_degenerado_sem_transmissao_so_o_primeiro_caso_deixa_de_ser_suscetivel` | `test_e06_degenerate_no_transmission_only_the_first_case_stops_being_susceptible` | **yes** |
| `test_e06b_a_transmissao_cresce_com_infection_rate` | `test_e06b_transmission_grows_with_infection_rate` | **yes** |
| `test_e07_extremo_sem_recuperacao_no_horizonte_nao_ha_recuperados` | `test_e07_extreme_no_recovery_within_the_horizon_no_recovered` | **yes** |
| `test_e08_extremo_sem_primeiro_caso_nada_muda` | `test_e08_extreme_no_first_case_nothing_changes` | **yes** |
| `test_e09_a_incubacao_dura_incubation_period_passos` | `test_e09_incubation_lasts_incubation_period_steps` | **yes** |
| `test_e09b_a_fase_infecciosa_dura_recover_period_passos` | `test_e09b_the_infectious_phase_lasts_recover_period_steps` | **yes** |
| `test_e10_o_primeiro_caso_surge_em_first_infection_time` | `test_e10_the_first_case_appears_at_first_infection_time` | **yes** |

The identifiers `V01` to `V11`, `C01` to `C11` and `E01` to `E10` did not change.

## 5. Command-line arguments, environment variables and adapter names

### 5.1 Command-line arguments

| Old | New | Where |
|---|---|---|
| `--codigo` | `--code` | experiments scripts 00 to 04 and 10 |
| `--saida` | `--output` | experiments scripts 00 to 04 and 10, `repeatability.py`, `recovery.py`, `effects.py` |
| `--sementes` | `--seeds` | `01_base.py`, `02_sensitivity.py` |
| `--alvo` | `--target` | `03_calibration.py` |
| `--resumo-base` | `--base-summary` | `03_calibration.py`, `04_noise_floor.py` |
| `--sementes-ga` | `--ga-seeds` | `03_calibration.py`, `recovery.py` |
| `--processos` | `--processes` | `03_calibration.py`, `recovery.py` |
| `--resultados` | `--results` | `05_figures.py`, `20_analysis.py` |
| `--rotulo` | `--label` | `10_run_variant.py` |

Unchanged: `--sim`. Values of `--target`: `linear` (unchanged) and `sintetico`, now `synthetic`.

### 5.2 Environment variables, cache folder and stop file

| Old | New | What it is |
|---|---|---|
| `MESA_FONTE` | `MESA_SOURCE` | path of a clone of Mesa |
| `~/eclesiasim-outros-simuladores` | `~/eclesiasim-other-simulators` | default cache folder |
| `eclesiasim-versao-original/` | `eclesiasim-original-version/` | original version inside the cache folder, now written with the English names |
| `repos-corrigidos/` | `repos-corrected/` | corrected copy of ABM_Epidemic inside the cache folder |
| `PARAR` | `STOP` | file that stops the programs |

Unchanged: `ECLESIASIM_CACHE`, `ABM_EPIDEMIC_REPO`, `VIRUS_NUM_NODES`.

### 5.3 Adapters (`other-simulators/adapters/`)

| Old | New | Paper |
|---|---|---|
| `NOME` | `NAME` |  |
| `SERIE` | `SERIES` |  |
| `ESTADOS` | `STATES` |  |
| `PONTOS` | `POINTS` |  |
| `PADRAO` | `DEFAULT` |  |
| `ComSeed` | `WithSeed` | **yes** |
| `construir()` | `build()` |  |
| `simular()` | `simulate()` |  |
| `semente` | `seed` |  |
| `com_seed` | `with_seed` |  |
| `devolver_modelo` | `return_model` |  |
| `modelo_mod` | `model_mod` |  |
| `agentes_mod` | `agents_mod` |  |
| `parar()` | `stop_requested()` |  |
| `Calibracao` | `Calibration` |  |
| `avaliar()` | `evaluate()` |  |
| `avaliar_sem_fixar()` | `evaluate_without_fixing()` |  |
| `decodificar()` | `decode()` |  |
| `rodar()` | `run()` |  |
| `abm_epidemic_corrigido` | `abm_epidemic_corrected` | **yes** |

The simulator names `mesa_virus`, `covid_abm`, `abm_epidemic` and `eclesiasim_original` did not change.

## 6. CSV columns, JSON keys and text values

### 6.1 CSV columns

| Old | New | Paper |
|---|---|---|
| `NAO_CRENTE` | `NON_BELIEVER` | **yes** |
| `ENTUSIASTA` | `ENTHUSIAST` | **yes** |
| `DISCIPULO` | `DISCIPLE` | **yes** |
| `INATIVO` | `INACTIVE` | **yes** |
| `MEMBRESIA` | `MEMBERSHIP` | **yes** |
| `p_saida` | `p_exit` | **yes** |
| `proporcao_inicial` | `initial_proportion` | **yes** |
| `probabilidade_p` | `rewiring_probability` | **yes** |
| `topologia_rede` | `network_topology` | **yes** |
| `membresia_inicial` | `initial_membership` |  |
| `membresia_pico` | `peak_membership` | **yes** |
| `membresia_final` | `final_membership` | **yes** |
| `entusiastas_final` | `final_enthusiasts` |  |
| `discipulos_final` | `final_disciples` |  |
| `inativos_final` | `final_inactive` |  |
| `nao_crentes_final` | `final_non_believers` |  |
| `t_pico` | `t_peak` |  |
| `semente` | `seed` | **yes** |
| `semente_ga` | `ga_seed` |  |
| `semente_modelo` | `model_seed` | **yes** |
| `estado_global` | `global_state` | **yes** |
| `hash_serie` | `series_hash` | **yes** |
| `parametro` | `parameter` |  |
| `valor` | `value` |  |
| `alvo` | `target` |  |
| `alvo_valor` | `target_value` |  |
| `geracao` | `generation` |  |
| `rmse_medio` | `rmse_mean` |  |
| `rmse_melhor` | `rmse_best` |  |
| `genes_brutos` | `raw_genes` |  |
| `genes_fora_dos_limites` | `genes_out_of_bounds` |  |
| `avaliacoes` | `evaluations` |  |
| `simulacoes` | `simulations` |  |
| `tempo_s` | `time_s` |  |
| `rmse_reavaliado_media_30` | `rmse_reevaluated_mean_30` |  |
| `rmse_reavaliado_dp_30` | `rmse_reevaluated_sd_30` |  |
| `membresia_media` | `membership_mean` |  |
| `membresia_dp` | `membership_sd` |  |
| `pico` | `peak` | **yes** |
| `passo_do_pico` | `peak_step` |  |
| `aptidao` | `fitness` | **yes** |
| `aptidao_rmse` | `fitness_rmse` |  |
| `variante` | `variant` |  |
| `condicao` | `condition` |  |
| `execucao` | `run` |  |
| `rmse_30_media` | `rmse_30_mean` |  |
| `rmse_30_dp` | `rmse_30_sd` |  |
| `recuperados` | `recovered` |  |

Columns built from other names follow the same rule: `NAO_CRENTE_mean` is now `NON_BELIEVER_mean` (also `_std`, `_min`, `_max`, for the five series), `membresia_pico_mean` is now `peak_membership_mean` (also `_std`, for every indicator), and `recuperado_<parameter>` is now `recovered_<parameter>` (`recuperado_p_saida` is now `recovered_p_exit`).

### 6.2 Text values in CSV cells and JSON strings

| Old | New |
|---|---|
| `passou` | `passed` |
| `FALHOU` | `FAILED` |
| `aprovados` | `tests_passed` |
| `estrela` | `star` |
| `sintetico` | `synthetic` |
| `abm_epidemic_corrigido` | `abm_epidemic_corrected` |
| `rastro_duracao_entusiasmo_convertidos_(coletas: agentes)` | `trace_enthusiasm_duration_of_converts_(collections: agents)` |
| `pequeno-mundo` | `small-world` |
| `A: seed fixa, globais diferentes` | `A: fixed seed, different globals` |
| `B: seed fixa, globais iguais` | `B: fixed seed, same globals` |
| `C: sem seed no construtor, globais iguais` | `C: no seed in the constructor, same globals` |
| `maximo de inativos:` | `maximum inactive:` |
| `minimo de nao crentes:` | `minimum non-believers:` |
| `soma dos estados igual a 1000 em todas as coletas` | `sum of states equal to 1000 in all collections` |
| `varreduras nas 5 primeiras chamadas:` | `sweeps in the first 5 calls:` |
| `Os entusiastas iniciais viram discipulos na coleta` | `The initial enthusiasts become disciples at collection` |

Sentences with numbers inside (the numbers are kept):

| Old (example) | New |
|---|---|
| `model.steps = 6 apos 5 chamadas` | `model.steps = 6 after 5 calls` |
| `nao crentes: de 946 a 946` | `non-believers: from 946 to 946` |
| `pontos diferentes na serie de discipulos: 107 de 120` | `differing points in the disciple series: 107 of 120` |
| `soma minima 1000, maxima 1000` | `minimum sum 1000, maximum 1000` |
| `6 de 10` | `6 of 10` |

### 6.3 JSON keys

| Old | New |
|---|---|
| `A_passo_duplicado_O_contra_P` | `A_duplicated_step_O_versus_P` |
| `B_rede_sem_semente` | `B_unseeded_network` |
| `C_original_contra_corrigida_O_contra_PS` | `C_original_versus_corrected_O_versus_PS` |
| `D_ordem_fixa_contra_ordem_sorteada_PS_contra_PSA` | `D_fixed_order_versus_random_order_PS_versus_PSA` |
| `E_rastreamento` | `E_tracing` |
| `F_testes_aprovados` | `F_tests_passed` |
| `F_testes_que_falham` | `F_failing_tests` |
| `amplitude_maxima` | `maximum_range` |
| `amplitude_maxima_do_passo_do_pico` | `maximum_range_of_peak_step` |
| `amplitude_maxima_do_pico` | `maximum_range_of_peak` |
| `amplitude_media_dentro_da_semente` | `mean_range_within_seed` |
| `amplitude_media_do_passo_do_pico` | `mean_range_of_peak_step` |
| `amplitude_media_do_pico` | `mean_range_of_peak` |
| `aptidao_do_mesmo_individuo_30_avaliacoes` | `fitness_of_same_individual_30_evaluations` |
| `aptidao_ga_parametros_verdadeiros` | `ga_fitness_true_parameters` |
| `aptidao_melhor_por_rodada` | `best_fitness_by_run` |
| `aptidao_min_geracao_0` | `min_fitness_generation_0` |
| `aptidao_min_geracao_10` | `min_fitness_generation_10` |
| `aptidao_parametros_verdadeiros` | `fitness_true_parameters` |
| `aptidao_verdadeiros_30x_globais_fixados_min_max` | `fitness_true_30x_globals_fixed_min_max` |
| `aptidao_verdadeiros_30x_globais_fixados_valores_distintos` | `fitness_true_30x_globals_fixed_distinct_values` |
| `aptidao_verdadeiros_30x_globais_livres_min_max` | `fitness_true_30x_globals_free_min_max` |
| `aptidao_verdadeiros_30x_globais_livres_valores_distintos` | `fitness_true_30x_globals_free_distinct_values` |
| `casos_ao_final_(100_menos_suscetiveis)` | `final_cases_(100_minus_susceptibles)` |
| `casos_ao_final_com_infection_rate_` | `final_cases_with_infection_rate_` |
| `condicoes` | `conditions` |
| `conservacao_populacao` | `population_conservation` |
| `death_rate_documentada` | `documented_death_rate` |
| `detalhe` | `detail` |
| `dif_das_medias` | `diff_of_means` |
| `dif_pareada_dp` | `paired_diff_sd` |
| `dif_pareada_media` | `paired_diff_mean` |
| `diferenca_media_por_passo_(P-O)` | `mean_difference_by_step_(P-O)` |
| `diferenca_rmse_verdadeiros_menos_solucoes` | `rmse_difference_true_minus_solutions` |
| `dp` | `sd` |
| `dp_dentro_da_mesma_semente` | `sd_within_same_seed` |
| `dp_total_300` | `sd_total_300` |
| `duracao_do_entusiasmo_dos_convertidos` | `enthusiasm_duration_of_converts` |
| `erro_padrao_media_de_3` | `standard_error_of_mean_of_3` |
| `execucoes` | `runs` |
| `execucoes_em_que_ocorreu` | `runs_in_which_it_occurred` |
| `fracao_da_variancia_dentro_da_mesma_semente` | `variance_fraction_within_same_seed` |
| `fracao_grau<=3` | `fraction_degree<=3` |
| `grau_max` | `degree_max` |
| `grau_medio` | `degree_mean` |
| `grau_min` | `degree_min` |
| `ic95_bootstrap` | `ci95_bootstrap` |
| `indicadores` | `indicators` |
| `infectados_no_passo_119` | `infected_at_step_119` |
| `limites` | `bounds` |
| `linhas_da_serie` | `series_rows` |
| `maior_soma_dos_estados_com_reinfection_rate_` | `largest_sum_of_states_with_reinfection_rate_` |
| `maximo` | `maximum` |
| `media` | `mean` |
| `media_dos_modulos` | `mean_absolute_value` |
| `mesma_semente_global_e_do_modelo_reproduz` | `same_global_and_model_seed_reproduces` |
| `minimo` | `minimum` |
| `mortos_ao_final_sobre_infectados_alguma_vez` | `final_dead_over_ever_infected` |
| `mortos_ao_final_sobre_populacao` | `final_dead_over_population` |
| `mortos_sobre_infectados_com_todos_infectados_e_graves` | `dead_over_infected_with_all_infected_and_severe` |
| `parametros_recuperados_por_rodada` | `parameters_recovered_by_run` |
| `parametros_verdadeiros` | `true_parameters` |
| `parcela_da_variancia_dentro_da_seed` | `variance_share_within_seed` |
| `passo_em_que_os_suscetiveis_chegam_a_zero` | `step_at_which_susceptibles_reach_zero` |
| `pico_de_infectados` | `peak_infected` |
| `pico_medio` | `mean_peak` |
| `plataforma` | `platform` |
| `pontos` | `points` |
| `primeira_coleta_sem_infectados_com_recovery_days_21_e_sd_0` | `first_collection_without_infected_with_recovery_days_21_and_sd_0` |
| `processador` | `processor` |
| `rastro_duracao_entusiasmo_convertidos_(coletas: agentes)` | `trace_enthusiasm_duration_of_converts_(collections: agents)` |
| `rastro_transicoes_nao_crente_para_inativo_entre_coletas` | `trace_non_believer_to_inactive_transitions_between_collections` |
| `rastro_transicoes_observadas_total` | `trace_observed_transitions_total` |
| `recuperou_todos_nas_tres_rodadas` | `recovered_all_in_the_three_runs` |
| `rede_padrao` | `default_network` |
| `rmse_30_solucoes_media` | `rmse_30_solutions_mean` |
| `rmse_30_verdadeiros_dp` | `rmse_30_true_sd` |
| `rmse_30_verdadeiros_media` | `rmse_30_true_mean` |
| `rmse_contra_o_alvo_linear_do_repositorio` | `rmse_against_the_repository_linear_target` |
| `rmse_entre_as_series_de_membros_ativos_por_semente` | `rmse_between_active_member_series_by_seed` |
| `rmse_parametros_verdadeiros_dp_30` | `rmse_true_parameters_sd_30` |
| `rmse_parametros_verdadeiros_media_30` | `rmse_true_parameters_mean_30` |
| `rotulo` | `label` |
| `seeds_com_as_10_execucoes_identicas` | `seeds_with_the_10_runs_identical` |
| `sementes` | `seeds` |
| `sementes_com_diferenca` | `seeds_with_difference` |
| `sementes_do_modelo_com_as_10_series_identicas` | `model_seeds_with_the_10_series_identical` |
| `sementes_em_que_O[t]_==_P[t+1]_para_t_de_1_a_119_nos_quatro_estados` | `seeds_in_which_O[t]_==_P[t+1]_for_t_from_1_to_119_in_the_four_states` |
| `serie` | `series` |
| `series_distintas` | `distinct_series` |
| `series_distintas_entre_30_seeds` | `distinct_series_across_30_seeds` |
| `series_distintas_no_total_de_300` | `distinct_series_out_of_300` |
| `severe_documentado` | `documented_severe` |
| `so_semente_do_modelo_reproduz` | `model_seed_alone_reproduces` |
| `steps_apos_5_chamadas` | `steps_after_5_calls` |
| `t_do_maximo` | `t_of_maximum` |
| `t_do_minimo` | `t_of_minimum` |
| `tempo_medio_por_simulacao_s` | `mean_time_per_simulation_s` |
| `tempo_total_s` | `total_time_s` |
| `testes` | `tests` |
| `testes_aprovados` | `tests_passed` |
| `testes_total` | `tests_total` |
| `time_apos_5_chamadas` | `time_after_5_calls` |
| `total_de_parametros` | `total_parameters` |
| `transicoes_nao_crente_para_inativo` | `non_believer_to_inactive_transitions` |
| `transicoes_total` | `transitions_total` |
| `valores_distintos` | `distinct_values` |
| `varreduras_5_primeiras_chamadas` | `sweeps_first_5_calls` |
| `varreduras_por_chamada_step_(5_primeiras)` | `sweeps_per_step_call_(5_first_calls)` |
| `versoes` | `versions` |

Keys built from a variant label follow the same rule: `O_media` is now `O_mean` and `O_dp` is now `O_sd` (also for `P`, `PS` and `PSA`). The keys `model.steps_apos_5_chamadas` and `simulator.time_apos_5_chamadas` are now `model.steps_after_5_calls` and `simulator.time_after_5_calls`. The prefixes `casos_ao_final_com_infection_rate_` and `maior_soma_dos_estados_com_reinfection_rate_` are followed by a number in the files. Transition keys such as `NAO_CRENTE->INATIVO` use the new state names (`NON_BELIEVER->INACTIVE`).

### 6.4 Stored pytest outputs (`other-simulators/results/tests_*.txt`)

The test names of section 4.3 and the paths were replaced. The printed lines changed as follows:

| Old | New |
|---|---|
| `outros-simuladores` | `other-simulators` |
| `testes/test_` | `tests/test_` |
| `casos ao final por infection_rate:` | `final cases by infection_rate:` |
| `coletas como exposto:` | `collections as exposed:` |
| `coletas como infectado:` | `collections as infected:` |
| `primeira coleta com um caso:` | `first collection with a case:` |
| `proporcao de mortos` | `proportion of dead` |
| `, documentada` | `, documented` |
| `grau medio` | `mean degree` |
| `erro padrao` | `standard error` |
| `ad.ESTADOS` | `ad.STATES` |
| `ad.modelo_mod` | `ad.model_mod` |
| `== dias` | `== days` |
| `abs(mortos - taxa) <= 4 * ep` | `abs(dead - rate) <= 4 * se` |
