import subprocess
import sys
import json
import yaml
import joblib
import mlflow
import mlflow.sklearn

# Charger les paramètres
with open('params.yaml', encoding='utf-8') as f:
    P = yaml.safe_load(f)

# Configuration MLflow
mlflow.set_tracking_uri('http://127.0.0.1:5000')
mlflow.set_experiment('tp2-pipeline')

# Exécution principale
with mlflow.start_run(run_name='pipeline'):

    # Exécuter les trois étapes
    for etape in ['preparer', 'entrainer', 'evaluer']:

        with mlflow.start_run(run_name=etape, nested=True):

            print(f"Execution de l'etape : {etape}")

            subprocess.run(
                [sys.executable, f'src/{etape}.py'],
                check=True
            )

    # Charger les métriques
    with open('reports/metrics.json', encoding='utf-8') as f:
        mets = json.load(f)

    # Enregistrer les paramètres et les métriques
    mlflow.log_params({
        **P['preparation'],
        **P['entrainement']
    })

    mlflow.log_metrics(mets)
    mlflow.log_artifact('reports/confusion.png')

    # Vérifier le seuil de validation
    seuil = P['validation']['seuil_f1']

    if mets['f1'] >= seuil:

        modele = joblib.load('models/model.pkl')

        mlflow.sklearn.log_model(
            sk_model=modele,
            name='model',
            registered_model_name='fraude-tp2',
            skops_trusted_types=['sklearn.tree._tree.Tree']
        )

        mlflow.set_tag('statut', 'accepte')

        print(
            f"Modele accepte : F1 {mets['f1']} >= {seuil}"
        )

    else:
        mlflow.set_tag('statut', 'refuse')

        print(
            f"Modele refuse : F1 {mets['f1']} < {seuil}"
        )
