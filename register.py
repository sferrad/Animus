import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri("http://localhost:5000")

version = mlflow.register_model("models:/m-333f4583334340d485723324bf3fffda", "iris-classifier")

client = MlflowClient()
client.set_registered_model_alias("iris-classifier", "champion", version.version)