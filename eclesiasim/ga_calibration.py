import numpy as np
import math
from deap import base, creator, tools
import warnings

warnings.filterwarnings("ignore")

from model import EclesiaSimModel

BOUNDS = [(0.001, 0.20), (1.0, 60.0), (1.0, 10.0), (0.01, 0.25), (0.0, 0.05)]

NUM_STEPS = 120
TARGET_SERIES = np.linspace(40,600, NUM_STEPS)

creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
creator.create("Individual", list, fitness=creator.FitnessMin)

toolbox = base.Toolbox()

def random_parameter(index):
    low, high = BOUNDS[index]
    return np.random.uniform(low, high)

toolbox.register("attr_beta", random_parameter, 0)
toolbox.register("attr_tau", random_parameter, 1)
toolbox.register("attr_delta", random_parameter, 2)
toolbox.register("attr_prop", random_parameter, 3)
toolbox.register("attr_pexit", random_parameter, 4)

toolbox.register(
    "individual",
    tools.initCycle,
    creator.Individual,
    (toolbox.attr_beta, toolbox.attr_tau, toolbox.attr_delta, toolbox.attr_prop, toolbox.attr_pexit),
    n=1
)

SIMULATION_SEED = 42
NUM_REPLICATES = 3


def compute_rmse(simulated, real):
    if len(simulated) != len(real):
        return float('inf')

    squared_errors = [(s - r) ** 2 for s, r in zip(simulated, real)]
    mean_squared_error = sum(squared_errors) / len(squared_errors)
    rmse = math.sqrt(mean_squared_error)

    return rmse


def evaluate_fitness(individual):
    beta_float, tau_float, delta_float, prop_float, pexit_float = individual

    beta_float = np.clip(beta_float, BOUNDS[0][0], BOUNDS[0][1])
    tau_float = np.clip(tau_float, BOUNDS[1][0], BOUNDS[1][1])
    delta_float = np.clip(delta_float, BOUNDS[2][0], BOUNDS[2][1])
    prop_float = np.clip(prop_float, BOUNDS[3][0], BOUNDS[3][1])
    pexit_float = np.clip(pexit_float, BOUNDS[4][0], BOUNDS[4][1])

    tau = max(1, int(round(tau_float)))
    delta = max(1, int(round(delta_float)))

    if beta_float <= 0.0001:
        print(f"[WARNING] Invalid beta: {beta_float:.6f}")
        return float('inf'),

    all_rmses = []

    for i in range(NUM_REPLICATES):
        try:
            # Create and run the model
            model = EclesiaSimModel(
                num_agents=1000,
                network_topology="small-world",
                tau=tau,
                beta=beta_float,
                delta=delta,
                initial_proportion=prop_float,
                p_exit=pexit_float,
                seed=SIMULATION_SEED + i
            )

            model.datacollector.collect(model)

            for step in range(NUM_STEPS - 1):  # Runs 119 times
                model.step()
                model.datacollector.collect(model)

            data_df = model.datacollector.get_model_vars_dataframe()

            if 'ENTHUSIAST' not in data_df or 'DISCIPLE' not in data_df:
                print(f"[ERROR] Expected variables not found in the DataCollector.")
                return float('inf'),

            simulated_membership = data_df['ENTHUSIAST'] + data_df['DISCIPLE']

            if len(simulated_membership) != len(TARGET_SERIES):
                print(f"[ERROR] Different length: simulated={len(simulated_membership)} | expected={len(TARGET_SERIES)}")
                return float('inf'),

            rmse = compute_rmse(simulated_membership.values, TARGET_SERIES)
            all_rmses.append(rmse)

        except Exception as e:
            print(f"[ERROR] Simulation failed with parameters {individual}: {e}")
            return float('inf'),

    return (np.mean(all_rmses),)

toolbox.register("evaluate", evaluate_fitness)

POPULATION_SIZE = 100
NUM_GENERATIONS = 10
CXPB = 0.7
MUTPB = 0.4


toolbox.register("mate", tools.cxBlend, alpha=0.5)
toolbox.register("mutate", tools.mutGaussian, mu=0, sigma=1.5, indpb=0.2)
toolbox.register("select", tools.selTournament, tournsize=7)
toolbox.register("population", tools.initRepeat, list, toolbox.individual)

def main_ga():
    pop = toolbox.population(n=POPULATION_SIZE)
    hof = tools.HallOfFame(1)
    stats = tools.Statistics(lambda ind: ind.fitness.values)
    stats.register("avg", np.mean)
    stats.register("min", np.min)

    invalid_ind = [ind for ind in pop if not ind.fitness.valid]
    fitnesses = toolbox.map(toolbox.evaluate, invalid_ind)
    for ind, fit in zip(invalid_ind, fitnesses):
        ind.fitness.values = fit

    hof.update(pop)

    log = tools.Logbook()
    record = stats.compile(pop)
    log.record(gen=0, **record)
    print(f"--- Generation 0 (Initial) --- Minimum RMSE: {record['min']:.2f}")

    for gen in range(1, NUM_GENERATIONS + 1):

        offspring = toolbox.select(pop, len(pop))
        offspring = [toolbox.clone(ind) for ind in offspring]

        for child1, child2 in zip(offspring[::2], offspring[1::2]):
            if np.random.rand() < CXPB:
                toolbox.mate(child1, child2)
                del child1.fitness.values
                del child2.fitness.values

            if np.random.rand() < MUTPB:
                toolbox.mutate(child1)
                del child1.fitness.values
            if np.random.rand() < MUTPB:
                toolbox.mutate(child2)
                del child2.fitness.values

        invalid_ind = [ind for ind in offspring if not ind.fitness.valid]
        fitnesses = toolbox.map(toolbox.evaluate, invalid_ind)
        for ind, fit in zip(invalid_ind, fitnesses):
            ind.fitness.values = fit

        pop[:] = offspring
        hof.update(pop)

        record = stats.compile(pop)
        log.record(gen=gen, **record)
        print(f"--- Generation {gen} --- Minimum RMSE: {record['min']:.2f}")

    best_solution = hof[0]
    return best_solution, log


if __name__ == "__main__":
    best_params, logbook = main_ga()

    beta_final = np.clip(best_params[0], BOUNDS[0][0], BOUNDS[0][1])
    tau_final = np.clip(best_params[1], BOUNDS[1][0], BOUNDS[1][1])
    delta_final = np.clip(best_params[2], BOUNDS[2][0], BOUNDS[2][1])
    prop_final = np.clip(best_params[3], BOUNDS[3][0], BOUNDS[3][1])
    pexit_final = np.clip(best_params[4], BOUNDS[4][0], BOUNDS[4][1])

    print("\n--- CALIBRATION FINISHED ---")
    print(f"Final Minimum RMSE: {best_params.fitness.values[0]:.2f}")
    print(f"Best Parameters Found:")
    print(f"\nBeta (Conversion): {beta_final * 100:.2f}%")
    print(f"Tau (Enthusiasm, months): {int(round(tau_final))}")
    print(f"Delta (Isolation, connections): {int(round(delta_final))}")
    print(f"Initial Proportion of Enthusiasts: {prop_final * 100:.2f}%")
    print(f"Exit Rate (Secularization): {pexit_final * 100:.2f}%")
