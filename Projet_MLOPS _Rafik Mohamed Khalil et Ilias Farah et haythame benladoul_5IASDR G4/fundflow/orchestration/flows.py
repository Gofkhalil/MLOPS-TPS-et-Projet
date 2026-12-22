from pathlib import Path

from prefect import flow, task

from fundflow.data.collector import collect
from fundflow.data.prepare import prepare
from fundflow.ml.run import run
from fundflow.ml.evaluate_test import evaluate
from fundflow.ml.tracking import log_experiments
from fundflow.ml.monitoring import run_monitoring
from fundflow.ml.explain import explain_selected_regressor
from fundflow.ml.quality_gate import run_gate


@task(retries=2,retry_delay_seconds=5,timeout_seconds=1800)
def collect_task(root: str): return collect(Path(root))


@task(timeout_seconds=1800)
def prepare_task(root: str): return prepare(Path(root))


@task(timeout_seconds=1800)
def train_task(root: str): return run(Path(root))


@task(timeout_seconds=1800)
def evaluate_task(root: str): return evaluate(Path(root))


@task(timeout_seconds=1800)
def tracking_task(root: str): return log_experiments(Path(root))


@task(timeout_seconds=1800)
def monitoring_task(root: str): return run_monitoring(Path(root))


@task(timeout_seconds=1800)
def explain_task(root: str): return explain_selected_regressor(Path(root))


@task(timeout_seconds=120)
def quality_gate_task(root: str): return run_gate(Path(root))


@flow(name="FundFlow weekly MLOps lifecycle",log_prints=True)
def fundflow_training_flow(root: str = "."):
    collection=collect_task(root)
    if collection.get("errors"): raise RuntimeError(f"Collecte incomplète: {len(collection['errors'])} erreur(s)")
    quality=prepare_task(root)
    if not quality.get("valid"): raise RuntimeError("Quality gate données refusé")
    training=train_task(root)
    gate=quality_gate_task(root)
    tested=evaluate_task(root)
    explanations=explain_task(root)
    monitored=monitoring_task(root)
    tracked=tracking_task(root)
    return {"collection":{"discovered":collection["discovered"],"downloaded":collection["downloaded"]},"quality":quality,"training":training,"model_quality_gate":gate,"test":tested,"explainability":explanations,"monitoring":monitored,"mlflow":tracked}


@flow(name="FundFlow data quality check",log_prints=True)
def validate_data_flow(root: str = "."):
    return prepare_task(root)


@flow(name="FundFlow collection",log_prints=True)
def collect_data_flow(root: str = "."):
    return collect_task(root)


@flow(name="FundFlow features and training",log_prints=True)
def training_flow(root: str = "."):
    return train_task(root)


@flow(name="FundFlow independent evaluation",log_prints=True)
def evaluation_flow(root: str = "."):
    return evaluate_task(root)


@flow(name="FundFlow explainability",log_prints=True)
def explainability_flow(root: str = "."):
    return explain_task(root)


@flow(name="FundFlow monitoring",log_prints=True)
def monitoring_flow(root: str = "."):
    return monitoring_task(root)


@flow(name="FundFlow retraining candidate",log_prints=True)
def retraining_flow(root: str = "."):
    return fundflow_training_flow(root)
