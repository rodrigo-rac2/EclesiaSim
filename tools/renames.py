"""Portuguese to English name tables used by the conversion tools in this folder.

The tables are data. Nothing here touches a number: every key is a name or a
sentence, and the tools replace them in the raw text of the files.
"""
import re

# --------------------------------------------------------------------- paths
DIRECTORIES = {
    "experimentos": "experiments",
    "resultados": "results",
    "verificacao": "verification",
    "correcoes": "corrections",
    "outros-simuladores": "other-simulators",
    "adaptadores": "adapters",
    "comum": "common",
    "testes": "tests",
}

# Source and document files, by base name.
SOURCE_FILES = {
    "agentes.py": "agents.py",
    "modelo.py": "model.py",
    "calibracao_ga.py": "ga_calibration.py",
    "agentes.md": "agents.md",
    "modelo.md": "model.md",
    "calibracao.md": "calibration.md",
    "test_verificacao.py": "test_verification.py",
    "00_verificacao.py": "00_verification.py",
    "02_sensibilidade.py": "02_sensitivity.py",
    "03_calibracao.py": "03_calibration.py",
    "04_piso_ruido.py": "04_noise_floor.py",
    "05_figuras.py": "05_figures.py",
    "06_confere_numeros_do_artigo.py": "06_check_paper_numbers.py",
    "versoes-pip-freeze.txt": "pip-freeze-versions.txt",
    "P_passo_unico.diff": "P_single_step.diff",
    "S_semente_na_rede.diff": "S_seed_in_network.diff",
    "PS_passo_e_semente.diff": "PS_step_and_seed.diff",
    "PSA_passo_semente_ordem_aleatoria.diff": "PSA_step_seed_random_order.diff",
    "00_montar_variantes.sh": "00_build_variants.sh",
    "10_executar_variante.py": "10_run_variant.py",
    "20_analise.py": "20_analysis.py",
    "00-protocolo-fixado-antes-dos-resultados.md": "00-protocol-fixed-before-the-results.md",
    "01-adendo-ao-protocolo.md": "01-protocol-addendum.md",
    "ga_comum.py": "ga_common.py",
    "efeitos.py": "effects.py",
    "recuperacao.py": "recovery.py",
    "repetibilidade.py": "repeatability.py",
}

# Result files: parts of the base name, replaced in this order.
RESULT_NAME_PARTS = [
    ("figura_efeito_dos_defeitos", "figure_effect_of_defects"),
    ("indicadores_por_semente", "indicators_by_seed"),
    ("indicadores_resumo", "indicators_summary"),
    ("resumo_por_passo", "summary_by_step"),
    ("resumo_comparacoes", "comparison_summary"),
    ("testes_por_variante", "tests_by_variant"),
    ("piso_ruido", "noise_floor"),
    ("verificacao", "verification"),
    ("sensibilidade", "sensitivity"),
    ("convergencia", "convergence"),
    ("repetibilidade", "repeatability"),
    ("recuperacao", "recovery"),
    ("corrigido", "corrected"),
    ("sintetico", "synthetic"),
    ("melhores", "best"),
    ("ambiente", "environment"),
    ("variante", "variant"),
    ("aptidao", "fitness"),
    ("efeitos", "effects"),
    ("execucao", "run"),
    ("curvas", "curves"),
    ("resumo", "summary"),
    ("testes", "tests"),
    ("bruto", "raw"),
    ("alvo", "target"),
]


def new_path(old):
    """New path of a tracked file, given its path before the translation."""
    parts = old.split("/")
    folders = [DIRECTORIES.get(p, p) for p in parts[:-1]]
    name = parts[-1]
    if name in SOURCE_FILES:
        name = SOURCE_FILES[name]
    elif "resultados" in parts[:-1]:
        for pt, en in RESULT_NAME_PARTS:
            name = name.replace(pt, en)
    return "/".join(folders + [name])


# ------------------------------------------------------------- model source
# Names of eclesiasim/agentes.py, modelo.py and calibracao_ga.py.
MODEL_NAMES = {
    "agentes": "agents",
    "modelo": "model",
    "calibracao_ga": "ga_calibration",
    "FielAgent": "CongregantAgent",
    "fiel_agents": "congregant_agents",
    "NAO_CRENTE": "NON_BELIEVER",
    "ENTUSIASTA": "ENTHUSIAST",
    "DISCIPULO": "DISCIPLE",
    "INATIVO": "INACTIVE",
    "TOTAL_VERIFICADO": "TOTAL_CHECKED",
    "estado_inicial": "initial_state",
    "estado": "state",
    "estados": "states",
    "tempo_entusiasta": "enthusiast_time",
    "grau_conexao": "connection_degree",
    "atualizar_isolamento": "update_isolation",
    "vizinhos_ids": "neighbor_ids",
    "vizinho_id": "neighbor_id",
    "vizinho": "neighbor",
    "coletar_estoques": "collect_stocks",
    "num_agentes": "num_agents",
    "topologia_rede": "network_topology",
    "proporcao_inicial": "initial_proportion",
    "p_saida": "p_exit",
    "probabilidade_p": "rewiring_probability",
    "NUM_PASSOS": "NUM_STEPS",
    "SERIE_ALVO": "TARGET_SERIES",
    "gerar_parametro_aleatorio": "random_parameter",
    "attr_psaida": "attr_pexit",
    "SIMULACAO_SEED": "SIMULATION_SEED",
    "NUM_REPETICOES": "NUM_REPLICATES",
    "calcular_rmse": "compute_rmse",
    "simulado": "simulated",
    "erros_quadrados": "squared_errors",
    "avaliar_fitness": "evaluate_fitness",
    "psaida_float": "pexit_float",
    "psaida_final": "pexit_final",
    "dados_df": "data_df",
    "membresia_simulada": "simulated_membership",
    "melhor_solucao": "best_solution",
    "melhor_params": "best_params",
    "ordem": "order",
}

# Text of the model source (messages and comments), replaced before the names.
MODEL_TEXT = [
    ('"pequeno-mundo"', '"small-world"'),
    ('"estrela"', '"star"'),
    ("Topologia de rede não reconhecida.", "Unrecognized network topology."),
    ("[AVISO] Beta inválido:", "[WARNING] Invalid beta:"),
    ("# Cria e roda o modelo", "# Create and run the model"),
    ("# Roda 119 vezes", "# Runs 119 times"),
    ("[ERRO] Variáveis esperadas não encontradas no DataCollector.", "[ERROR] Expected variables not found in the DataCollector."),
    ("[ERRO] Tamanho diferente: simulado=", "[ERROR] Different length: simulated="),
    (" | esperado=", " | expected="),
    ("[ERRO] Falha na simulação com parâmetros ", "[ERROR] Simulation failed with parameters "),
    ("--- Geração 0 (Inicial) --- RMSE Mínimo:", "--- Generation 0 (Initial) --- Minimum RMSE:"),
    ("--- Geração {gen} --- RMSE Mínimo:", "--- Generation {gen} --- Minimum RMSE:"),
    ("--- CALIBRAÇÃO CONCLUÍDA ---", "--- CALIBRATION FINISHED ---"),
    ("RMSE Final Mínimo:", "Final Minimum RMSE:"),
    ("Melhores Parâmetros Encontrados:", "Best Parameters Found:"),
    ("Beta (Conversão):", "Beta (Conversion):"),
    ("Tau (Entusiasmo, meses):", "Tau (Enthusiasm, months):"),
    ("Delta (Isolamento, conexões):", "Delta (Isolation, connections):"),
    ("Proporção Inicial de Entusiastas:", "Initial Proportion of Enthusiasts:"),
    ("Taxa de Saída (Secularização):", "Exit Rate (Secularization):"),
]

# ------------------------------------------------------------ result files
# Whole names: CSV columns, JSON keys and cell or string values. A name is
# replaced only when it is not part of a longer name.
STATES = {
    "NAO_CRENTE": "NON_BELIEVER",
    "ENTUSIASTA": "ENTHUSIAST",
    "DISCIPULO": "DISCIPLE",
    "INATIVO": "INACTIVE",
    "MEMBRESIA": "MEMBERSHIP",
}
PARAMETERS = {
    "p_saida": "p_exit",
    "proporcao_inicial": "initial_proportion",
    "probabilidade_p": "rewiring_probability",
    "topologia_rede": "network_topology",
}
INDICATORS = {
    "membresia_inicial": "initial_membership",
    "membresia_pico": "peak_membership",
    "membresia_final": "final_membership",
    "entusiastas_final": "final_enthusiasts",
    "discipulos_final": "final_disciples",
    "inativos_final": "final_inactive",
    "nao_crentes_final": "final_non_believers",
    "t_pico": "t_peak",
}
TEST_NAMES = {
    "T1_conservacao_da_populacao": "T1_population_conservation",
    "T2_uma_varredura_por_chamada_de_step": "T2_one_sweep_per_step_call",
    "T3_contador_de_passos_igual_ao_numero_de_chamadas": "T3_step_counter_equals_number_of_calls",
    "T4_semente_do_modelo_repete_a_execucao": "T4_model_seed_reproduces_the_run",
    "T5_nenhuma_transicao_proibida": "T5_no_forbidden_transition",
    "T6_degenerado_beta_zero_sem_conversao": "T6_degenerate_beta_zero_no_conversion",
    "T7_extremo_p_saida_zero_sem_inativos": "T7_extreme_p_exit_zero_no_inactive",
    "T8_extremo_sem_entusiastas_iniciais_nada_muda": "T8_extreme_no_initial_enthusiasts_nothing_changes",
    "T9_entusiasmo_inicial_dura_tau_chamadas": "T9_initial_enthusiasm_lasts_tau_calls",
    "T10_rede_estrela_executa_e_conserva": "T10_star_network_runs_and_conserves",
}
COLUMNS = {
    "semente": "seed",
    "semente_ga": "ga_seed",
    "semente_modelo": "model_seed",
    "estado_global": "global_state",
    "hash_serie": "series_hash",
    "parametro": "parameter",
    "valor": "value",
    "alvo": "target",
    "alvo_valor": "target_value",
    "geracao": "generation",
    "rmse_medio": "rmse_mean",
    "rmse_melhor": "rmse_best",
    "genes_brutos": "raw_genes",
    "genes_fora_dos_limites": "genes_out_of_bounds",
    "avaliacoes": "evaluations",
    "simulacoes": "simulations",
    "tempo_s": "time_s",
    "rmse_reavaliado_media_30": "rmse_reevaluated_mean_30",
    "rmse_reavaliado_dp_30": "rmse_reevaluated_sd_30",
    "membresia_media": "membership_mean",
    "membresia_dp": "membership_sd",
    "pico": "peak",
    "passo_do_pico": "peak_step",
    "aptidao": "fitness",
    "aptidao_rmse": "fitness_rmse",
    "variante": "variant",
    "condicao": "condition",
    "execucao": "run",
    "rmse_30_media": "rmse_30_mean",
    "rmse_30_dp": "rmse_30_sd",
    "recuperados": "recovered",
}
VALUES = {
    "passou": "passed",
    "FALHOU": "FAILED",
    "aprovados": "tests_passed",
    "estrela": "star",
    "sintetico": "synthetic",
    "abm_epidemic_corrigido": "abm_epidemic_corrected",
}
JSON_KEYS = {
    "A_passo_duplicado_O_contra_P": "A_duplicated_step_O_versus_P",
    "B_rede_sem_semente": "B_unseeded_network",
    "C_original_contra_corrigida_O_contra_PS": "C_original_versus_corrected_O_versus_PS",
    "D_ordem_fixa_contra_ordem_sorteada_PS_contra_PSA": "D_fixed_order_versus_random_order_PS_versus_PSA",
    "E_rastreamento": "E_tracing",
    "F_testes_aprovados": "F_tests_passed",
    "F_testes_que_falham": "F_failing_tests",
    "amplitude_maxima": "maximum_range",
    "amplitude_maxima_do_passo_do_pico": "maximum_range_of_peak_step",
    "amplitude_maxima_do_pico": "maximum_range_of_peak",
    "amplitude_media_dentro_da_semente": "mean_range_within_seed",
    "amplitude_media_do_passo_do_pico": "mean_range_of_peak_step",
    "amplitude_media_do_pico": "mean_range_of_peak",
    "aptidao_do_mesmo_individuo_30_avaliacoes": "fitness_of_same_individual_30_evaluations",
    "aptidao_ga_parametros_verdadeiros": "ga_fitness_true_parameters",
    "aptidao_melhor_por_rodada": "best_fitness_by_run",
    "aptidao_min_geracao_0": "min_fitness_generation_0",
    "aptidao_min_geracao_10": "min_fitness_generation_10",
    "aptidao_parametros_verdadeiros": "fitness_true_parameters",
    "aptidao_verdadeiros_30x_globais_fixados_min_max": "fitness_true_30x_globals_fixed_min_max",
    "aptidao_verdadeiros_30x_globais_fixados_valores_distintos": "fitness_true_30x_globals_fixed_distinct_values",
    "aptidao_verdadeiros_30x_globais_livres_min_max": "fitness_true_30x_globals_free_min_max",
    "aptidao_verdadeiros_30x_globais_livres_valores_distintos": "fitness_true_30x_globals_free_distinct_values",
    "condicoes": "conditions",
    "conservacao_populacao": "population_conservation",
    "death_rate_documentada": "documented_death_rate",
    "detalhe": "detail",
    "dif_das_medias": "diff_of_means",
    "dif_pareada_dp": "paired_diff_sd",
    "dif_pareada_media": "paired_diff_mean",
    "diferenca_rmse_verdadeiros_menos_solucoes": "rmse_difference_true_minus_solutions",
    "dp": "sd",
    "dp_dentro_da_mesma_semente": "sd_within_same_seed",
    "dp_total_300": "sd_total_300",
    "duracao_do_entusiasmo_dos_convertidos": "enthusiasm_duration_of_converts",
    "erro_padrao_media_de_3": "standard_error_of_mean_of_3",
    "execucoes": "runs",
    "execucoes_em_que_ocorreu": "runs_in_which_it_occurred",
    "fracao_da_variancia_dentro_da_mesma_semente": "variance_fraction_within_same_seed",
    "grau_max": "degree_max",
    "grau_medio": "degree_mean",
    "grau_min": "degree_min",
    "ic95_bootstrap": "ci95_bootstrap",
    "indicadores": "indicators",
    "infectados_no_passo_119": "infected_at_step_119",
    "limites": "bounds",
    "linhas_da_serie": "series_rows",
    "maximo": "maximum",
    "media": "mean",
    "media_dos_modulos": "mean_absolute_value",
    "minimo": "minimum",
    "mesma_semente_global_e_do_modelo_reproduz": "same_global_and_model_seed_reproduces",
    "steps_apos_5_chamadas": "steps_after_5_calls",
    "time_apos_5_chamadas": "time_after_5_calls",
    "mortos_ao_final_sobre_infectados_alguma_vez": "final_dead_over_ever_infected",
    "mortos_ao_final_sobre_populacao": "final_dead_over_population",
    "mortos_sobre_infectados_com_todos_infectados_e_graves": "dead_over_infected_with_all_infected_and_severe",
    "parametros_recuperados_por_rodada": "parameters_recovered_by_run",
    "parametros_verdadeiros": "true_parameters",
    "parcela_da_variancia_dentro_da_seed": "variance_share_within_seed",
    "passo_em_que_os_suscetiveis_chegam_a_zero": "step_at_which_susceptibles_reach_zero",
    "pico_de_infectados": "peak_infected",
    "pico_medio": "mean_peak",
    "plataforma": "platform",
    "pontos": "points",
    "primeira_coleta_sem_infectados_com_recovery_days_21_e_sd_0": "first_collection_without_infected_with_recovery_days_21_and_sd_0",
    "processador": "processor",
    "rastro_transicoes_nao_crente_para_inativo_entre_coletas": "trace_non_believer_to_inactive_transitions_between_collections",
    "rastro_transicoes_observadas_total": "trace_observed_transitions_total",
    "recuperou_todos_nas_tres_rodadas": "recovered_all_in_the_three_runs",
    "rede_padrao": "default_network",
    "rmse_30_solucoes_media": "rmse_30_solutions_mean",
    "rmse_30_verdadeiros_dp": "rmse_30_true_sd",
    "rmse_30_verdadeiros_media": "rmse_30_true_mean",
    "rmse_contra_o_alvo_linear_do_repositorio": "rmse_against_the_repository_linear_target",
    "rmse_entre_as_series_de_membros_ativos_por_semente": "rmse_between_active_member_series_by_seed",
    "rmse_parametros_verdadeiros_dp_30": "rmse_true_parameters_sd_30",
    "rmse_parametros_verdadeiros_media_30": "rmse_true_parameters_mean_30",
    "rotulo": "label",
    "seeds_com_as_10_execucoes_identicas": "seeds_with_the_10_runs_identical",
    "sementes": "seeds",
    "sementes_com_diferenca": "seeds_with_difference",
    "sementes_do_modelo_com_as_10_series_identicas": "model_seeds_with_the_10_series_identical",
    "serie": "series",
    "series_distintas": "distinct_series",
    "series_distintas_entre_30_seeds": "distinct_series_across_30_seeds",
    "series_distintas_no_total_de_300": "distinct_series_out_of_300",
    "severe_documentado": "documented_severe",
    "so_semente_do_modelo_reproduz": "model_seed_alone_reproduces",
    "t_do_maximo": "t_of_maximum",
    "t_do_minimo": "t_of_minimum",
    "tempo_medio_por_simulacao_s": "mean_time_per_simulation_s",
    "tempo_total_s": "total_time_s",
    "testes": "tests",
    "testes_aprovados": "tests_passed",
    "testes_total": "tests_total",
    "total_de_parametros": "total_parameters",
    "transicoes_nao_crente_para_inativo": "non_believer_to_inactive_transitions",
    "transicoes_total": "transitions_total",
    "valores_distintos": "distinct_values",
    "varreduras_5_primeiras_chamadas": "sweeps_first_5_calls",
    "versoes": "versions",
}
# Names built from other names.
COMPOSED = {}
for _pt, _en in STATES.items():
    for _s in ("mean", "std", "min", "max"):
        COMPOSED[f"{_pt}_{_s}"] = f"{_en}_{_s}"
for _pt, _en in INDICATORS.items():
    for _s in ("mean", "std"):
        COMPOSED[f"{_pt}_{_s}"] = f"{_en}_{_s}"
for _v in ("O", "P", "PS", "PSA"):
    COMPOSED[f"{_v}_media"] = f"{_v}_mean"
    COMPOSED[f"{_v}_dp"] = f"{_v}_sd"
for _p in ("I0", "beta", "death_rate", "delta", "first_infection_time", "gain_resistance_chance", "incubation_period",
           "infection_rate", "initial_outbreak_size", "progression_period", "progression_sd", "ptrans", "recover_period",
           "recovery_chance", "recovery_days", "recovery_sd", "reinfection_rate", "severe", "tau", "virus_check_frequency",
           "virus_spread_chance"):
    COMPOSED[f"recuperado_{_p}"] = f"recovered_{_p}"
COMPOSED["recuperado_p_saida"] = "recovered_p_exit"
COMPOSED["recuperado_proporcao_inicial"] = "recovered_initial_proportion"

RESULT_NAMES = {**STATES, **PARAMETERS, **INDICATORS, **TEST_NAMES, **COLUMNS, **VALUES, **JSON_KEYS, **COMPOSED}

# Pieces of text that are not a single name (they hold spaces, brackets or
# other signs). Replaced first, exactly as written, in this order.
RESULT_TEXT = [
    ("sementes_em_que_O[t]_==_P[t+1]_para_t_de_1_a_119_nos_quatro_estados",
     "seeds_in_which_O[t]_==_P[t+1]_for_t_from_1_to_119_in_the_four_states"),
    ("rastro_duracao_entusiasmo_convertidos_(coletas: agentes)", "trace_enthusiasm_duration_of_converts_(collections: agents)"),
    ("varreduras_por_chamada_step_(5_primeiras)", "sweeps_per_step_call_(5_first_calls)"),
    ("casos_ao_final_(100_menos_suscetiveis)", "final_cases_(100_minus_susceptibles)"),
    ("casos_ao_final_com_infection_rate_", "final_cases_with_infection_rate_"),
    ("maior_soma_dos_estados_com_reinfection_rate_", "largest_sum_of_states_with_reinfection_rate_"),
    ("diferenca_media_por_passo_(P-O)", "mean_difference_by_step_(P-O)"),
    ("fracao_grau<=3", "fraction_degree<=3"),
    ("pequeno-mundo", "small-world"),
    ("A: seed fixa, globais diferentes", "A: fixed seed, different globals"),
    ("B: seed fixa, globais iguais", "B: fixed seed, same globals"),
    ("C: sem seed no construtor, globais iguais", "C: no seed in the constructor, same globals"),
    ("maximo de inativos: ", "maximum inactive: "),
    ("minimo de nao crentes: ", "minimum non-believers: "),
    ("soma dos estados igual a 1000 em todas as coletas", "sum of states equal to 1000 in all collections"),
    ("varreduras nas 5 primeiras chamadas: ", "sweeps in the first 5 calls: "),
    ("Os entusiastas iniciais viram discipulos na coleta ", "The initial enthusiasts become disciples at collection "),
]
# Sentences with numbers inside. The numbers are captured and written back unchanged.
RESULT_PATTERNS = [
    (r"model\.steps = (\d+) apos (\d+) chamadas", r"model.steps = \1 after \2 calls"),
    (r"nao crentes: de (\d+) a (\d+)", r"non-believers: from \1 to \2"),
    (r"pontos diferentes na serie de discipulos: (\d+) de (\d+)", r"differing points in the disciple series: \1 of \2"),
    (r"soma minima (\d+), maxima (\d+)", r"minimum sum \1, maximum \2"),
    (r"(?<![\w.])(\d+) de (\d+)(?![\w.])", r"\1 of \2"),
]

# ----------------------------------------------------- pytest output files
# Test functions of other-simulators/tests, by the part after the identifier.
PYTEST_NAMES = {
    "soma_dos_estados_igual_a_populacao_com_reinfeccao": "state_counts_sum_to_population_with_reinfection",
    "soma_dos_estados_igual_a_populacao": "state_counts_sum_to_population",
    "cada_chamada_de_step_percorre_os_agentes_vivos_uma_vez": "each_step_call_visits_the_living_agents_once",
    "cada_chamada_de_step_percorre_os_agentes_uma_vez": "each_step_call_visits_the_agents_once",
    "contador_de_passos_e_coletas_iguais_ao_numero_de_chamadas": "step_counter_and_collections_equal_the_number_of_calls",
    "seed_do_modelo_repete_a_execucao_com_outro_estado_global": "model_seed_reproduces_the_run_with_another_global_state",
    "seeds_diferentes_dao_series_diferentes": "different_seeds_give_different_series",
    "o_construtor_aceita_seed": "the_constructor_accepts_seed",
    "mesma_seed_e_mesmo_estado_global_repetem_e_seeds_diferentes_diferem": "same_seed_and_same_global_state_reproduce_and_different_seeds_differ",
    "mesma_seed_e_mesmo_estado_global_repetem": "same_seed_and_same_global_state_reproduce",
    "sem_a_subclasse_o_estado_global_repete_a_execucao": "without_the_subclass_the_global_state_reproduces_the_run",
    "nenhuma_transicao_proibida": "no_forbidden_transition",
    "degenerado_sem_transmissao_so_o_primeiro_caso_deixa_de_ser_suscetivel": "degenerate_no_transmission_only_the_first_case_stops_being_susceptible",
    "degenerado_sem_transmissao_os_suscetiveis_nao_mudam": "degenerate_no_transmission_susceptibles_do_not_change",
    "degenerado_sem_transmissao_os_infectados_nao_aumentam": "degenerate_no_transmission_infected_do_not_increase",
    "a_transmissao_cresce_com_infection_rate": "transmission_grows_with_infection_rate",
    "extremo_sem_recuperacao_no_horizonte_nao_ha_recuperados": "extreme_no_recovery_within_the_horizon_no_recovered",
    "extremo_sem_recuperacao_nao_ha_resistentes_nem_queda_de_infectados": "extreme_no_recovery_no_resistant_and_no_drop_in_infected",
    "extremo_sem_letalidade_nao_ha_mortos": "extreme_no_lethality_no_dead",
    "extremo_sem_primeiro_caso_nada_muda": "extreme_no_first_case_nothing_changes",
    "extremo_sem_infectados_iniciais_nada_muda": "extreme_no_initial_infected_nothing_changes",
    "extremo_sem_surto_inicial_nada_muda": "extreme_no_initial_outbreak_nothing_changes",
    "extremo_sem_ganho_de_resistencia_nao_ha_resistentes": "extreme_no_resistance_gain_no_resistant",
    "a_incubacao_dura_incubation_period_passos": "incubation_lasts_incubation_period_steps",
    "a_fase_infecciosa_dura_recover_period_passos": "the_infectious_phase_lasts_recover_period_steps",
    "infeccao_inicial_dura_recovery_days_passos": "initial_infection_lasts_recovery_days_steps",
    "o_primeiro_caso_surge_em_first_infection_time": "the_first_case_appears_at_first_infection_time",
    "proporcao_de_mortos_igual_a_death_rate": "proportion_of_dead_equals_death_rate",
    "proporcao_inicial_de_infectados_igual_a_I0": "initial_proportion_of_infected_equals_I0",
    "surto_inicial_tem_o_tamanho_pedido": "initial_outbreak_has_the_requested_size",
    "grau_medio_da_rede_igual_ao_parametro": "mean_network_degree_equals_the_parameter",
}
# Text printed by the tests and source lines quoted in the failure reports.
PYTEST_TEXT = [
    ("outros-simuladores", "other-simulators"),
    ("testes/test_", "tests/test_"),
    ("casos ao final por infection_rate:", "final cases by infection_rate:"),
    ("coletas como exposto:", "collections as exposed:"),
    ("coletas como infectado:", "collections as infected:"),
    ("primeira coleta com um caso:", "first collection with a case:"),
    ("proporcao de mortos ", "proportion of dead "),
    (", documentada ", ", documented "),
    ("grau medio ", "mean degree "),
    (" erro padrao ", " standard error "),
    ("ad.ESTADOS", "ad.STATES"),
    ("ad.modelo_mod", "ad.model_mod"),
    ("== dias", "== days"),
    ("abs(mortos - taxa) <= 4 * ep", "abs(dead - rate) <= 4 * se"),
]


def name_pattern(names):
    """Regular expression that finds any of the names when it stands alone."""
    alternatives = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    return re.compile(r"(?<![A-Za-z0-9_])(?:" + alternatives + r")(?![A-Za-z0-9_])")


def replace_names(text, names):
    return name_pattern(names).sub(lambda m: names[m.group(0)], text)
