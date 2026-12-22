# Animus

Secure MLOps pipeline: train, track, register, gate and serve a machine learning model, end to end.

> Status: work in progress.

## Goal

Build a reproducible chain that takes a model from training to a served API, with automated quality and security checks at each step.

## Stack

- **MLflow**: experiment tracking and model registry
- **scikit-learn**: model training (Iris dataset as a first use case)
- **FastAPI**: model serving
- **Docker / Docker Compose**: packaging and local orchestration
- **GitHub Actions**: CI, retraining and quality gate

## Roadmap

- [ ] MLflow tracking server in Docker, with persistent backend and artifact stores
- [ ] Training script logging parameters, metrics and model
- [ ] Model registered in the MLflow registry, loaded by alias
- [ ] FastAPI service serving the registered model (`/predict`, `/health`)
- [ ] Whole stack started with a single command
- [ ] CI pipeline: retrain and block if the metric is below a threshold
- [ ] Security: image scanning, secrets management

## Architecture

_Diagram to come._

## Getting started

_Instructions to come._
