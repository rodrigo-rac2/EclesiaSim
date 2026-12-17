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

## Tests

The tests are in `tests/`.

```bash
pip install -r experiments/scripts/requirements-utf8.txt pytest
python -m pytest            # fast suite
python -m pytest -m slow    # regression of the numbers of the paper, several minutes
```

| File | Content |
|---|---|
| `test_verification.py` | The ten verification tests (properties of the run) |
| `test_agents.py`, `test_model.py`, `test_ga_calibration.py` | Unit tests: agent, transition rules, model, decoding of the chromosome and fitness function |
| `test_experiments_flow.py` | Integration test of the experiment programs, with a short run and fixed seeds |
| `test_paper_numbers.py` | Runs the programs of `experiments/` again on the original version and compares each number cited in the paper |

The slow tests need the tag `original-version` in the clone. The fast suite runs on GitHub Actions at each push and pull request (`.github/workflows/tests.yml`).

## Experiments

The programs, the corrections and the simulation data are in [`experiments/`](experiments/README.md). The same checks applied to three public simulators are in [`other-simulators/`](other-simulators/README.md). The original version of the code, before the corrections, is at the tag `original-version`.

## Names in English

The repository was translated from Portuguese to English. [`RENAMES.md`](RENAMES.md) lists every old name and its new name: folders and files, model parameters and states, tests, command-line arguments, CSV columns, JSON keys and the tag. The tag `versao-original` is kept and points to the same commit as `original-version`. The scripts in [`tools/`](tools/) made the mechanical part of the translation and check that no stored number changed.

## License

Code and data under the MIT license. See [`LICENSE`](LICENSE).
