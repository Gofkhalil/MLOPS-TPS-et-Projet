from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
import time
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow.models import infer_signature
from fundflow.ml.quality_gate import evaluate_gate


EXPERIMENTS={"regression":"FundFlow-Regression","classification":"FundFlow-Classification","exceptional_outflow":"FundFlow-Risk"}


class FLAMLBundleModel(mlflow.pyfunc.PythonModel):
    def load_context(self, context):
        import joblib
        self.bundle=joblib.load(context.artifacts["bundle"])

    def predict(self, context, model_input, params=None):
        from fundflow.ml.automl import FLAMLRegressorBundle
        return FLAMLRegressorBundle(self.bundle).predict(model_input)


def log_experiments(root: Path) -> list[dict]:
    root=Path(root);tracking=os.getenv("MLFLOW_TRACKING_URI",f"sqlite:///{(root/'mlflow.db').as_posix()}")
    mlflow.set_tracking_uri(tracking)
    train=pd.read_parquet(root/"data/splits/train.parquet")
    meta=json.loads((root/"models/experiments/validation_metrics.json").read_text(encoding="utf-8"))
    gate=evaluate_gate(meta,root=root)
    sha=hashlib.sha256((root/"data/reference/download_manifest.json").read_bytes()).hexdigest()
    try: commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
    except Exception: commit="uncommitted"
    mlflow.sklearn.autolog(log_models=False,disable=False)
    # First estimator is deliberately fit inside an autolog run, then the explicit runs below add domain metadata.
    baseline_rows=train.dropna(subset=["label_net_flow_ratio_pct"])
    baseline_name=min((x for x in meta["results"] if x["task"]=="regression"),key=lambda x:x["mae"])["name"]
    if len(baseline_rows)>5:
        baseline_model=__import__("joblib").load(root/f"models/experiments/{baseline_name}.joblib")
        auto_exp=mlflow.set_experiment(EXPERIMENTS["regression"])
        with mlflow.start_run(experiment_id=auto_exp.experiment_id,run_name="autolog-first-estimator"):
            auto_x=baseline_rows[meta["features"]+["category"]].astype({c:float for c in meta["features"]})
            baseline_model.fit(auto_x,baseline_rows.label_net_flow_ratio_pct)
            mlflow.log_param("autolog_demo","scikit-learn fit captured by MLflow autolog")
    logged=[]
    selected={task:next((x for x in meta["results"] if x.get("name")==name),None) for task,name in gate["selected_models"].items() if name}
    selected={task:row for task,row in selected.items() if row is not None}
    selected_ids={x["name"] for x in selected.values()}
    for result in meta["results"]:
        if result["task"] not in EXPERIMENTS: continue
        name=result["name"]; path=root/f"models/experiments/{name}.joblib"
        if not path.exists(): continue
        model=__import__("joblib").load(path)
        experiment=mlflow.set_experiment(EXPERIMENTS[result["task"]])
        with mlflow.start_run(experiment_id=experiment.experiment_id,run_name=name) as run:
            mlflow.log_params({k:str(v) for k,v in result.items() if isinstance(v,(str,int,float,bool))})
            mlflow.log_param("seed",42);mlflow.log_param("data_manifest_sha256",sha)
            mlflow.set_tags({"git_commit":commit,"data_version":sha,"task":result["task"],"features":";".join(meta["features"]),"train_period":"2016–2023","validation_period":"2024–2025","test_period":"2026","quality_gate_passed":str(gate["passed"])})
            for key,value in result.items():
                if isinstance(value,(int,float)) and value is not None: mlflow.log_metric(key,float(value))
            sample=train[meta["features"]+["category"]].head(2)
            sample[meta["features"]]=sample[meta["features"]].astype(float)
            start=time.perf_counter()
            for _ in range(50): output=model.predict(sample)
            latency_ms=(time.perf_counter()-start)*1000/50
            mlflow.log_metric("latency_inference_ms",latency_ms)
            mlflow.log_metric("model_size_bytes",path.stat().st_size)
            signature=infer_signature(sample,output)
            # These estimator tree nodes are trusted because they were fit locally in this repository.
            info=mlflow.sklearn.log_model(model,name="model",signature=signature,input_example=sample,skops_trusted_types=["numpy.dtype","sklearn.tree._tree.Tree","sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor"])
            mlflow.log_artifact(str(path),artifact_path="joblib_export")
            mlflow.log_artifact(str(root/"models/experiments/validation_metrics.json"),artifact_path="reports")
            registered_name={"regression":"FundFlow-Regression","classification":"FundFlow-Classification","exceptional_outflow":"FundFlow-Risk"}[result["task"]]
            registry_version=None
            if name in selected_ids:
                version=mlflow.register_model(info.model_uri,registered_name)
                client=mlflow.MlflowClient()
                if gate["passed"]: client.set_registered_model_alias(registered_name,"candidate",version.version)
                registry_version=version.version
            logged.append({"run_id":run.info.run_id,"experiment":EXPERIMENTS[result["task"]],"registry_name":registered_name if registry_version else None,"version":registry_version,"alias":"candidate" if registry_version and gate["passed"] else None,"quality_gate_passed":gate["passed"],"selected_on_validation":name in selected_ids})
    regression_name=gate["selected_models"].get("regression","")
    if regression_name.startswith("flaml_budget_"):
        score=next((x for x in json.loads((root/"reports/flaml_leaderboard.json").read_text(encoding="utf-8"))["results"] if f"flaml_budget_{x['budget_seconds']}s"==regression_name),None)
        bundle=root/f"models/automl/{regression_name}.joblib"
        if score and bundle.exists():
            experiment=mlflow.set_experiment(EXPERIMENTS["regression"])
            with mlflow.start_run(experiment_id=experiment.experiment_id,run_name=regression_name) as run:
                mlflow.log_params({"automl":"FLAML","estimator":score["estimator"],"time_budget_seconds":score["budget_seconds"],"seed":42,"validation_period":"2024-2025","data_manifest_sha256":sha})
                mlflow.log_metrics({"validation_mae_ratio_pct_points":score["validation_mae_ratio_pct_points"],"fit_wall_seconds":score["fit_wall_seconds"],"inference_p50_ms":score["inference_p50_ms"],"model_size_bytes":score["model_size_bytes"]})
                mlflow.set_tags({"git_commit":commit,"data_version":sha,"task":"regression","quality_gate_passed":str(gate["passed"]),"selected_on_validation":"true"})
                sample=train[meta["features"]+["category"]].head(2).copy();sample[meta["features"]]=sample[meta["features"]].astype(float)
                model_info=mlflow.pyfunc.log_model(name="model",python_model=FLAMLBundleModel(),artifacts={"bundle":str(bundle)},input_example=sample)
                mlflow.log_artifact(str(bundle),artifact_path="joblib_export")
                version=mlflow.register_model(model_info.model_uri,"FundFlow-Regression")
                if gate["passed"]: mlflow.MlflowClient().set_registered_model_alias("FundFlow-Regression","candidate",version.version)
                logged.append({"run_id":run.info.run_id,"experiment":EXPERIMENTS["regression"],"registry_name":"FundFlow-Regression","version":version.version,"alias":"candidate" if gate["passed"] else None,"quality_gate_passed":gate["passed"],"selected_on_validation":True,"source":"FLAML"})
    return logged


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument("--root",type=Path,default=Path.cwd());args=parser.parse_args()
    print(json.dumps(log_experiments(args.root),ensure_ascii=False,indent=2))
