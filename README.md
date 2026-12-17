# EclesiaSim

EclesiaSim is a project that combines Agent-Based Modelling (ABM) and System Dynamics (SD) to analyse, in a comparative way, growth and dropout in some congregations of the Brazilian Northeast.

## 🏗️ Architecture

The project follows a modular architecture, organized in layers of responsibility: Agent Definition, Simulation Environment and Optimization Layer (Calibration).

## 🛠️ Technologies and Tools

* **Python 3.13**
* **Mesa**: framework for Agent-Based Modelling.
* **DEAP**: framework for Genetic Algorithms (Calibration).
* **Pandas**: processing and analysis of the historical data.
* **NetworkX (2.8.8)**: modelling of complex networks and connections between agents.
* **Matplotlib (3.10.6) / Numpy (2.3.3)**: mathematical support and visualization.

To install the dependencies, use the command below:

```bash
     pip install -r requirements.txt
```

## 📖 Documentation

The detailed documentation of each file can be found below:
* 👥 [**Agents**](eclesiasim/docs/agents.md)
* ⚙️ [**Model**](eclesiasim/docs/model.md)
* 🧬 [**Calibration**](eclesiasim/docs/calibration.md)

## 💻 How to Run
To run a batch of tests and calibration, run the command:

---
    python ga_calibration.py

## Verification tests

The ten verification tests are in `tests/`.

```bash
pip install pytest
python -m pytest tests
```

## Experiments

The programs, the corrections and the simulation data are in [`experiments/`](experiments/README.md). The same checks applied to three public simulators are in [`other-simulators/`](other-simulators/README.md). The original version of the code, before the corrections, is at the tag `original-version`.

## Names in English

The repository was translated from Portuguese to English. [`RENAMES.md`](RENAMES.md) lists every old name and its new name: folders and files, model parameters and states, tests, command-line arguments, CSV columns, JSON keys and the tag. The tag `versao-original` is kept and points to the same commit as `original-version`. The scripts in [`tools/`](tools/) made the mechanical part of the translation and check that no stored number changed.

## License

Code and data under the MIT license. See [`LICENSE`](LICENSE).
