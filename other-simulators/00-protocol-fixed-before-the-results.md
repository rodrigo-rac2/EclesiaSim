# Protocol fixed before the inspection of the behaviour of the candidates

> Translation note. This is the English translation of the protocol. The Portuguese text, unchanged since it was written, is the file `outros-simuladores/00-protocolo-fixado-antes-dos-resultados.md` at commit `804ec5c`. The translation changes no criterion or rule. File and parameter names follow the English names of the repository (see `RENAMES.md`).

This file was written before any candidate was run. It was not changed afterwards.

## Selection criteria

A simulator is included when it meets all the criteria below.

1. C1. The repository is public and has a declared open license.
2. C2. The model is agent-based.
3. C3. The model is stochastic.
4. C4. The code of the model (agents and model, without graphical interface, without tests and without notebooks) has between 100 and 1,000 lines, the same order of magnitude as the 322 lines of EclesiaSim.
5. C5. The model runs in Python without a graphical interface, with the dependencies installable by `pip`.
6. C6. The model has at least two numeric behaviour parameters and produces an aggregate time series.
7. C7. The model was not written by the authors of the paper.
8. C8. The model has its own documentation (description file, comments or paper) that states what the rules and the parameters mean. Without it, there is no way to classify a finding as a defect.

The sample must gather models distributed with a simulation library and at least one model by an independent author or published with a paper. The goal is three simulators, with a minimum of two. The candidates are examined in the order in which they appear in the search. The examination stops when the goal is reached. No simulator is removed after the checks are run.

## Adaptation rules, the same for all

- Steps and points: the series has 120 points (one initial collection and 119 steps), as in EclesiaSim. If the model ends earlier by its own rule, the horizon of the model itself is used, and this is recorded.
- Population and other values: default values of the simulator.
- Calibrated parameters: all the numeric behaviour parameters of the constructor (probabilities, rates, durations and initial condition). The population size, the size of the space, the structure of the network and the *seed* are left out.
- True parameters: default values of the simulator.
- Search interval of each parameter: from 0 (or from the smallest valid value) to 5 times the true value, limited to the largest valid value (1 for probabilities). In EclesiaSim, the upper bounds are 4 to 5 times the true values.
- Aggregate series: the one that counts the agents in the "active" state of the model (infected, in an epidemic model). The choice is recorded before the calibration is run.
- Genetic algorithm: the one of `eclesiasim/ga_calibration.py`, without change. Population of 100, 10 generations, `cxBlend` crossover (alpha 0.5) with probability 0.7, Gaussian mutation (sigma 1.5, `indpb` 0.2) with probability 0.4 per individual, tournament of 7, full replacement, fitness equal to the mean RMSE of 3 simulations with *seeds* 42, 43 and 44, genes limited to the interval at evaluation, integer parameters rounded.
- Target: mean of the aggregate series of 30 simulations (*seeds* 1 to 30) with the true parameters.
- Runs: three, with algorithm *seeds* 1, 2 and 3. Global generators fixed at 42 before each evaluation, as in `experiments/scripts/03_calibration.py`.
- Re-evaluation: 30 new *seeds* (101 to 130), for the solutions found and for the true parameters. Quantities: mean RMSE, standard deviation, and standard error of the mean of 3 replicates (standard deviation divided by the square root of 3).

## Recovery criterion

A parameter is considered recovered in a run when the value found differs from the true one by at most 20% of the true value. An integer parameter is compared after rounding. The calibration recovers the parameters of a simulator when all the parameters are recovered in the three runs. The values found are always reported, whatever the result.

## Defect criterion

A finding is a defect only when the code contradicts the documentation of the simulator itself or an explicit statement of intent in the code or in the paper. In the other cases, the finding is recorded as an observation.

## Checks

- Property tests: rules (forbidden transitions, degenerate and extreme cases), conservation of the population when the model provides for it, one call to `step()` visits the agents once and advances the counter by one, a duration parameter lasts the documented number of steps.
- Repeatability: same *seed* in two new runs, same *seed* with the global generators `random` and `numpy` in different states, and different *seeds*.
- Parameter recovery: as described above.
