# Animus

Secure MLOps pipeline: train, track, register, gate and serve a machine learning model, end to end.

> Status: work in progress. Training, tracking and model registry are working. Serving and CI are next.

## Goal

Build a reproducible chain that takes a model from training to a served API, with automated quality and security checks at each step.

## Stack

- **MLflow 3.18.2**: experiment tracking and model registry
- **scikit-learn 1.7.2**: model training (Iris dataset as a first use case)
- **Docker Compose**: local orchestration
- **FastAPI**: model serving (planned)
- **GitHub Actions**: CI, retraining and quality gate (planned)

## Getting started

Requirements: Docker, Docker Compose, Python 3.10.

Start the MLflow server:

```bash
make up
```

The UI is available at http://localhost:5000.

Install the Python dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Train a model:

```bash
python3 train.py --n-trees 100
```

Each run logs its parameters, metrics (accuracy, macro F1) and model to the `iris-classification` experiment.

Register the chosen model: set its model ID in `register.py`, then run it once.

```bash
python3 register.py
```

This creates a new version of `iris-classifier` and moves the `champion` alias to it.

## Make commands

| Command | Effect |
|---|---|
| `make up` | Start the MLflow server |
| `make down` / `make clean` | Stop it, keep the data |
| `make logs` | Follow the logs |
| `make ps` | Show the container status |
| `make fclean` | Stop it and **delete all MLflow data** (runs, registry, models) |
| `make re` | `fclean`, then `up` |

## Results

First comparison, on a 30-sample test set:

| Trees | Accuracy | Macro F1 |
|---|---|---|
| 1 | 0.967 | 0.957 |
| 10 | 0.967 | 0.957 |
| 100 | 1.000 | 1.000 |

The gap between these runs is a single flower, so it does not prove that 100 trees is better in general. The model was also selected on the test set: a real project would use a separate validation set.

## Design choices

- **Pinned versions**: same MLflow version on the client and the server, no `latest` tag.
- **Reproducible training**: fixed seeds for the data split and the model.
- **Persistent storage**: SQLite metadata and model artifacts both live on a mounted volume.
- **Models loaded by alias**: consumers ask for `iris-classifier@champion`, so changing or rolling back a model requires no code change.
- **Safe model format**: models are saved with skops instead of pickle, with a single explicitly trusted type.

## Roadmap

- [x] MLflow tracking server in Docker, with persistent backend and artifact stores
- [x] Training script logging parameters, metrics and model
- [x] Model registered in the MLflow registry with a `champion` alias
- [ ] FastAPI service serving the registered model (`/predict`, `/health`)
- [ ] Whole stack started with a single command
- [ ] CI pipeline: retrain and block if the metric is below a threshold
- [ ] Security: image scanning, secrets management

## Architecture

_Diagram to come._