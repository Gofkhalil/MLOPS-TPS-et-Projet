import sys
import json
import subprocess
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    ConfusionMatrixDisplay
)

# 1. Parametres
n_estimators = int(sys.argv[1])
max_depth = int(sys.argv[2])

# 2. Configuration MLflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp3-registre")

# 3. Preparation des dossiers
Path("reports").mkdir(parents=True, exist_ok=True)

# 4. Chargement des donnees
df = pd.read_csv("data/transactions.csv")

X = df.drop(columns=["fraude"]).astype("float64")
y = df["fraude"]

Xtr, Xte, ytr, yte = train_test_split(
    X, y,
    test_size=0.25,
    random_state=42
)

# 5. Entrainement et suivi MLflow
with mlflow.start_run(
    run_name=f"rf-{n_estimators}-{max_depth}"
):

    model = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        random_state=42
    )

    model.fit(Xtr, ytr)

    # 6. Predictions
    pred = model.predict(Xte)
    proba = model.predict_proba(Xte)[:, 1]

    # 7. Metriques
    metrics = {
        "f1": f1_score(yte, pred),
        "precision": precision_score(yte, pred),
        "recall": recall_score(yte, pred),
        "roc_auc": roc_auc_score(yte, proba)
    }

    mlflow.log_params({
        "n_estimators": n_estimators,
        "max_depth": max_depth
    })

    mlflow.log_metrics(metrics)

    # 8. Tracabilite Git
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True
        )
        commit = (
            result.stdout.strip()
            if result.returncode == 0
            else "non disponible"
        )
    except FileNotFoundError:
        commit = "non disponible"

    mlflow.set_tags({
        "auteur": "RAFIK Mohamed Khalil",
        "commit": commit,
        "jeu_de_donnees": "transactions v1"
    })

    # 9. Matrice de confusion
    ConfusionMatrixDisplay.from_predictions(
        yte, pred
    )

    plt.savefig(
        "reports/confusion.png",
        dpi=110,
        bbox_inches="tight"
    )
    plt.close()

    mlflow.log_artifact("reports/confusion.png")

    # 10. Importance des variables
    importances = dict(
        zip(
            X.columns,
            model.feature_importances_.round(4).tolist()
        )
    )

    with open(
        "reports/importances.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(importances, f, indent=2)

    mlflow.log_artifact("reports/importances.json")

    # 11. Enregistrement du modele avec signature
    mlflow.sklearn.log_model(
        model,
        name="model",
        input_example=Xte.iloc[:3],
        skops_trusted_types=["sklearn.tree._tree.Tree"]
    )

    # 12. Affichage des resultats
    print(f"\nModele : RF-{n_estimators}-{max_depth}")
    for metric, value in metrics.items():
        print(f"{metric} = {value:.4f}")

    print("Entrainement termine !")

