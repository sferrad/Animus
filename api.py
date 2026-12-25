from fastapi import FastAPI
from pydantic import BaseModel
import mlflow
import mlflow.sklearn
import os

tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
app = FastAPI()

mlflow.set_tracking_uri(tracking_uri)
modele = mlflow.sklearn.load_model("models:/iris-classifier@champion")


@app.get("/health")
def health():
    return {"status": "ok"}

class Iris(BaseModel):
    sepal_length: float
    sepal_width: float
    petal_length: float
    petal_width: float

@app.post("/predict")
def predict(iris: Iris):
    resultat = modele.predict([[iris.sepal_length, iris.sepal_width, iris.petal_length, iris.petal_width]])
    return {"prediction": int(resultat[0])}