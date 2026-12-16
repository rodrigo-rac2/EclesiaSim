"""Procedimento de calibracao do EclesiaSim, generalizado para outro simulador.

O algoritmo e o de eclesiasim/calibracao_ga.py (funcao main_ga), com as mesmas
constantes e a mesma ordem de sorteios. O que muda por simulador chega pelo
adaptador: os limites dos genes (BOUNDS), os genes inteiros e a funcao que roda
uma simulacao. A fixacao dos geradores globais antes de cada avaliacao e a
avaliacao em paralelo seguem experimentos/scripts/03_calibracao.py.
"""
import math
import random

import numpy as np
from deap import base, creator, tools

POPULATION_SIZE = 100
NUM_GENERATIONS = 10
CXPB = 0.7
MUTPB = 0.4
SIMULACAO_SEED = 42
NUM_REPETICOES = 3
SEMENTE_AVALIACAO = 42

if not hasattr(creator, "FitnessMin"):
    creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
    creator.create("Individual", list, fitness=creator.FitnessMin)


def calcular_rmse(simulado, real):
    if len(simulado) != len(real):
        return float("inf")
    erros_quadrados = [(s - r) ** 2 for s, r in zip(simulado, real)]
    return math.sqrt(sum(erros_quadrados) / len(erros_quadrados))


def decodificar(ind, ad):
    p = {}
    for i, (nome, _verd, lo, hi, inteiro) in enumerate(ad.PARAMS):
        v = float(np.clip(ind[i], lo, hi))
        p[nome] = int(round(v)) if inteiro else v
    return p


def rodar(ad, params, semente):
    """Uma simulacao com os geradores globais e o modelo na mesma semente (common.rodar)."""
    random.seed(semente)
    np.random.seed(semente)
    return ad.simular(params, semente)


class Calibracao:
    def __init__(self, ad, alvo):
        self.ad = ad
        self.alvo = np.asarray(alvo, dtype=float)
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
        tb.register("evaluate", self.avaliar)
        self.toolbox = tb

    def avaliar_sem_fixar(self, ind):
        p = decodificar(ind, self.ad)
        rm = []
        for i in range(NUM_REPETICOES):
            serie = self.ad.simular(p, SIMULACAO_SEED + i)[self.ad.SERIE].values
            rm.append(calcular_rmse(serie, self.alvo))
        return (np.mean(rm),)

    def avaliar(self, ind):
        random.seed(SEMENTE_AVALIACAO)
        np.random.seed(SEMENTE_AVALIACAO)
        return self.avaliar_sem_fixar(ind)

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
