from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
import mlflow
import mlflow.sklearn
import argparse
import sys
import os

tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")


parser = argparse.ArgumentParser()
parser.add_argument("--n-trees", type=int, default=100)
parser.add_argument("--min-f1", type=float, default=0.9)
args = parser.parse_args()
mlflow.set_tracking_uri(tracking_uri)
mlflow.set_experiment("iris-classification")

n_trees = args.n_trees
min_f1 = args.min_f1

X, y = load_iris(return_X_y=True)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=0
)

clf = RandomForestClassifier(n_estimators=n_trees, random_state=0)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)

acc = accuracy_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred, average="macro")

print("accuracy :", acc)
print("f1 :", f1)


with mlflow.start_run():
    mlflow.log_param("n_estimators", n_trees)
    mlflow.log_metric("f1", f1)
    mlflow.log_metric("accuracy", acc)
    mlflow.sklearn.log_model(clf, name="iris-model", skops_trusted_types=["sklearn.tree._tree.Tree"])

if f1 < min_f1:
    print("Wrong model f1 < ", min_f1)
    sys.exit(1)