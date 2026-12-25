# Animus

Secure MLOps pipeline: train, track, register, gate and serve a machine learning model, end to end.

> Status: training, registry, serving and CI quality gate are working. Image scanning is next.

## Architecture

```mermaid
flowchart LR
    subgraph local["Local machine"]
        train["train.py"]
        register["register.py"]
    end

    subgraph compose["Docker Compose"]
        mlflow["MLflow server<br/>tracking + registry"]
        api["FastAPI service<br/>/predict, /health"]
    end

    volume[("Volume<br/>SQLite + artifacts")]
    client["Client"]

    train -->|"params, metrics, model"| mlflow
    register -->|"new version + champion alias"| mlflow
    mlflow --- volume
    mlflow -->|"loads iris-classifier@champion"| api
    client -->|"4 measurements"| api
    api -->|"predicted species"| client
```

On each pull request, GitHub Actions retrains the model and blocks the merge if its F1 score is too low:

```mermaid
flowchart LR
    pr["Pull request"] --> ci["Retrain model"] --> gate{"F1 >= 0.9 ?"}
    gate -->|yes| merge["Merge allowed"]
    gate -->|no| block["Merge blocked"]
```

## Stack

- **MLflow 3.18.2**: experiment tracking and model registry
- **scikit-learn 1.7.2**: model training (Iris dataset as a first use case)
- **FastAPI**: model serving
- **Docker Compose**: local orchestration
- **GitHub Actions**: retraining and quality gate

## Getting started

Requirements: Docker, Docker Compose, Python 3.10.

**1. Install the Python dependencies**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Start MLflow and train a model**

```bash
docker compose up -d mlflow
python3 train.py --n-trees 100
```

The MLflow UI is available at http://localhost:5000.

**3. Register the model**

Copy the model ID (`m-...`) from the MLflow UI into `register.py`, then run it once:

```bash
python3 register.py
```

This creates a new version of `iris-classifier` and moves the `champion` alias to it.

**4. Start the whole stack**

```bash
make up
```

The first three steps are only needed once: the data is persistent, so `make up` is enough afterwards.

**5. Ask for a prediction**

```bash
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}'
```

```json
{"prediction": 0}
```

`0` is setosa, `1` is versicolor, `2` is virginica. Interactive documentation: http://localhost:8001/docs.

## Quality gate

`train.py` exits with an error when the macro F1 score is below `--min-f1`. The check is required on `main`, so a pull request with a weaker model cannot be merged.

Example with a single tree and a 0.96 threshold (F1 = 0.957):

![Merge blocked by the quality gate](docs/quality-gate.png)

## Make commands

| Command | Effect |
|---|---|
| `make up` | Build and start the stack |
| `make down` / `make clean` | Stop it, keep the data |
| `make restart` | Restart it, keep the data |
| `make logs` | Follow the logs |
| `make ps` | Show the container status |
| `make fclean` | Stop it and **delete all MLflow data** (runs, registry, models) |
| `make re` | `fclean`, then `up`: **deletes all MLflow data** |

After `make fclean` or `make re`, the API cannot start until a model is trained and registered again (steps 2 to 4).

## Results

First comparison, on a 30-sample test set:

| Trees | Accuracy | Macro F1 |
|---|---|---|
| 1 | 0.967 | 0.957 |
| 10 | 0.967 | 0.957 |
| 100 | 1.000 | 1.000 |

The gap between these runs is a single flower, so it does not prove that 100 trees is better in general.

## Design choices

- **Models loaded by alias**: the API asks for `iris-classifier@champion`, so changing or rolling back a model requires a restart, not a code change.
- **Reproducible training**: fixed seeds and pinned MLflow and scikit-learn versions. The CI gets the same score as a local run.
- **Same Python version** for training, CI and serving.
- **Safe model format**: models are saved with skops instead of pickle, with a single explicitly trusted type.
- **Restricted hosts**: MLflow only accepts requests addressed to `mlflow` and `localhost`, which protects against DNS rebinding.
- **Least privilege CI**: the workflow only has read access to the repository.
- **Input validation**: the API rejects missing or non-numeric fields before they reach the model.

## Known limits

- The model is selected on the test set. A real project would use a separate validation set.
- The API checks that inputs are numbers, not that they are realistic. It answers even for a flower that cannot exist.
- The API loads the model at startup, so it needs a restart to pick up a new `champion`.
- Registration is manual.
- There is no production monitoring or data drift detection.

## Roadmap

- [x] MLflow tracking server in Docker, with persistent backend and artifact stores
- [x] Training script logging parameters, metrics and model
- [x] Model registered in the MLflow registry with a `champion` alias
- [x] FastAPI service serving the registered model (`/predict`, `/health`)
- [x] Whole stack started with a single command
- [x] CI pipeline: retrain and block if the metric is below a threshold
- [ ] Security: image scanning, secrets detection