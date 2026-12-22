import json
import subprocess
from pathlib import Path

import yaml
from prefect import flow, task, get_run_logger

ROOT = Path(__file__).resolve().parent


@task(retries=2, retry_delay_seconds=10)
def rejouer_pipeline():
    logger = get_run_logger()

    result = subprocess.run(
        ["dvc", "repro"],
        cwd=ROOT,
        capture_output=True,
        text=True
    )

    output = result.stdout + "\n" + result.stderr
    logger.info(output[-2000:])

    if result.returncode != 0:
        raise RuntimeError("Echec DVC : " + output[-1000:])

    return "Pipeline DVC execute"


@task
def lire_metriques():
    chemin = ROOT / "reports" / "metrics.json"

    with open(chemin, encoding="utf-8") as f:
        metrics = json.load(f)

    get_run_logger().info(f"Metriques : {metrics}")
    return metrics


@task
def valider(metrics):
    chemin = ROOT / "params.yaml"

    with open(chemin, encoding="utf-8") as f:
        params = yaml.safe_load(f)

    seuil = float(params["validation"]["seuil_f1"])
    f1 = float(metrics["f1"])

    if f1 < seuil:
        raise ValueError(
            f"F1 {f1:.4f} < seuil {seuil} : modele refuse"
        )

    get_run_logger().info(
        f"F1 {f1:.4f} >= {seuil} : modele accepte"
    )

    return True


@task
def notifier(metrics):
    f1 = float(metrics["f1"])

    get_run_logger().info(
        f"NOTIFICATION equipe : nouveau modele F1={f1:.4f}"
    )


@flow(name="reentrainement-fraude", log_prints=True)
def reentrainement():
    rejouer_pipeline()

    metrics = lire_metriques()
    valider(metrics)
    notifier(metrics)


if __name__ == "__main__":
    reentrainement()
