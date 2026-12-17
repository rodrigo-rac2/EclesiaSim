# Definition of the model (`model.py`)

This document details how the environment is created and how the agents act on it. This is the central engine of the project.

## 📌 Main responsibilities

### 1. Initialization of the Population
Responsible for creating the environment where the agents will act (contact network) and for defining how many agents start in each state, based on the initial parameters.

### 2. Life Cycle
Coordinates the passage of time in the simulation. At each "round", the model orders the agents to interact and update their states.

### 3. Collection of Results
Monitors what happens during the simulation to generate the data (tables and charts) that will be shown in the interface.

---

## 🔗 Integration
The model acts as the "conductor":
* **With the Agents:** it uses the rules defined in `agents.py` to process the interactions.
* **With the Calibration:** it is called repeatedly by the file `ga_calibration.py` to test whether the parameters suggested by the Genetic Algorithm are effective.
