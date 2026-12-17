"""Calibration procedure of EclesiaSim, generalized to another simulator.

The algorithm is the one of eclesiasim/ga_calibration.py (function main_ga), with the same
constants and the same order of random draws. What changes per simulator comes from the
adapter: the bounds of the genes (BOUNDS), the integer genes and the function that runs
one simulation. Fixing the global generators before each evaluation and evaluating in
parallel follow experiments/scripts/03_calibration.py.
"""
import math
import random

import numpy as np
from deap import base, creator, tools

POPULATION_SIZE = 100
NUM_GENERATIONS = 10
CXPB = 0.7
MUTPB = 0.4
SIMULATION_SEED = 42
NUM_REPLICATES = 3
EVALUATION_SEED = 42

if not hasattr(creator, "FitnessMin"):
    creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
    creator.create("Individual", list, fitness=creator.FitnessMin)


def compute_rmse(simulated, real):
    if len(simulated) != len(real):
        return float("inf")
    squared_errors = [(s - r) ** 2 for s, r in zip(simulated, real)]
    return math.sqrt(sum(squared_errors) / len(squared_errors))


def decode(ind, ad):
    p = {}
    for i, (name, _true, lo, hi, integer) in enumerate(ad.PARAMS):
        v = float(np.clip(ind[i], lo, hi))
        p[name] = int(round(v)) if integer else v
    return p


def run(ad, params, seed):
    """One simulation with the global generators and the model on the same seed (common.run)."""
    random.seed(seed)
    np.random.seed(seed)
    return ad.simulate(params, seed)


class Calibration:
    def __init__(self, ad, target):
        self.ad = ad
        self.target = np.asarray(target, dtype=float)
        tb = base.Toolbox()
        attrs = []
        for i, (_n, _v, lo, hi, _int) in enumerate(ad.PARAMS):
            tb.register(f"attr_{i}", np.random.uniform, lo, hi)
            attrs.append(getattr(tb, f"attr_{i}"))
        tb.register("individual", tools.initCycle, creator.Individual, tuple(attrs), n=1)
        tb.register("mate", tools.cxBlend, alpha=0.5)
        tb.register("mutate", tools.mutGaussian, mu=0, sigma=1.5, indpb=0.2)
        tb.register("select", tools.selTournament, tournsize=7)
        tb.register("population", tools.initRepeat, list, tb.individual)
        tb.register("evaluate", self.evaluate)
        self.toolbox = tb

    def evaluate_without_fixing(self, ind):
        p = decode(ind, self.ad)
        rm = []
        for i in range(NUM_REPLICATES):
            series = self.ad.simulate(p, SIMULATION_SEED + i)[self.ad.SERIES].values
            rm.append(compute_rmse(series, self.target))
        return (np.mean(rm),)

    def evaluate(self, ind):
        random.seed(EVALUATION_SEED)
        np.random.seed(EVALUATION_SEED)
        return self.evaluate_without_fixing(ind)

    def main_ga(self):
        toolbox = self.toolbox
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
        log.record(gen=0, **stats.compile(pop))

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
            log.record(gen=gen, **stats.compile(pop))
        return hof[0], log
