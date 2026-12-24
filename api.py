from fastapi import FastAPI
from pydantic import BaseModel
import mlflow
import mlflow.sklearn

app = FastAPI()

mlflow.set_tracking_uri("http://localhost:5000")
modele = mlflow.sklearn.load_model("models:/iris-classifier@champion")


@app.get("/health")
def health():
    return {"statuts": "ok"}

class Iris(BaseModel):
    sepal_length: float
    sepal_width: float
    petal_length: float
    petal_width: float

@app.post("/predict")
def predict(iris: Iris):
    resultat = modele.predict([[iris.sepal_length, iris.sepal_width, iris.petal_length, iris.petal_width]])
    return {"prediction": int(resultat[0])}