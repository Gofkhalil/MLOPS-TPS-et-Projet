import os
import pandas as pd
import joblib
import mlflow
import mlflow.sklearn

from flaml import AutoML
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score

# Charger les donnees
df = pd.read_csv("data/transactions.csv")

X = df.drop(columns="fraude")
y = df["fraude"]

# Diviser les donnees
Xtr, Xte, ytr, yte = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42
)

# AutoML FLAML
automl = AutoML()

automl.fit(
    Xtr,
    ytr,
    task="classification",
    metric="f1",
    time_budget=-1,
    max_iter=25,
    seed=42,
    verbose=0
)

# Evaluation
predictions = automl.predict(Xte)
f1 = f1_score(yte, predictions)

print("Modele retenu :", automl.best_estimator)
print("F1 test :", round(f1, 4))

# Recuperer le modele
modele = automl.model.estimator

# Sauvegarde locale
os.makedirs("models", exist_ok=True)
joblib.dump(modele, "models/model_flaml.pkl")

# Connexion MLflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp6-automl-deploiement")

with mlflow.start_run(run_name="flaml-25-essais"):

    mlflow.log_params({
        "outil": "flaml",
        "max_iter": 25,
        "modele": automl.best_estimator,
        "seed": 42
    })

    mlflow.log_metric("f1", f1)

    mlflow.sklearn.log_model(
        sk_model=modele,
        name="model",
        input_example=Xte.head(3),
        serialization_format="cloudpickle",
        registered_model_name="fraude-flaml"
    )

print("SUCCES : modele FLAML enregistre dans MLflow")
