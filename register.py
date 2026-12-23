import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri("http://localhost:5000")

version = mlflow.register_model("models:/m-05ae23c0f66449548f606ba391798de2", "iris-classifier")

client = MlflowClient()
client.set_registered_model_alias("iris-classifier", "champion", version.version)