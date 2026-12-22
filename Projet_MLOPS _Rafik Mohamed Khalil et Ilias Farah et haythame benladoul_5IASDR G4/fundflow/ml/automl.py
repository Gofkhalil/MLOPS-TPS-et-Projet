from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import pandas as pd
import yaml
from flaml import AutoML
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder,StandardScaler

from fundflow.data.features import build_exact_horizon_labels,build_features
from fundflow.ml.train import temporal_masks


class FLAMLRegressorBundle:
    def __init__(self,bundle): self.bundle=bundle
    def fit(self,X,y=None): return self
    def predict(self,frame):
        return self.bundle["automl"].predict(self.bundle["preprocessor"].transform(frame[self.bundle["features"]]))


def load_regression_model(root:Path,name:str):
    import joblib
    root=Path(root)
    if name.startswith("flaml_budget_"):
        return FLAMLRegressorBundle(joblib.load(root/f"models/automl/{name}.joblib"))
    return joblib.load(root/f"models/experiments/{name}.joblib")


def run_automl(root:Path,budgets=(5,15,30))->dict:
    root=Path(root);params=yaml.safe_load((root/"params.yaml").read_text(encoding="utf-8"));data=pd.read_parquet(root/"data/processed/opcvm_weekly.parquet")
    labelled=build_exact_horizon_labels(build_features(data),params["data"]["horizon_days"]);masks=temporal_masks(labelled,params)
    train=labelled.loc[masks["train"]].dropna(subset=["label_net_flow_ratio_pct"]);val=labelled.loc[masks["validation"]].dropna(subset=["label_net_flow_ratio_pct"])
    excluded={"date","category","target_date","future_net_flow_mad","label_net_flow_ratio_pct","label_outflow","subscriptions_mad","redemptions_mad","net_flow_mad"}
    numeric=[c for c in train.select_dtypes(include="number") if c not in excluded and not c.startswith("label_")];cols=numeric+["category"]
    preprocess=ColumnTransformer([("numeric",make_pipeline(SimpleImputer(strategy="median",add_indicator=True),StandardScaler()),numeric),("category",OneHotEncoder(handle_unknown="ignore"),["category"])])
    xt=preprocess.fit_transform(train[cols]);xv=preprocess.transform(val[cols]);scores=[]
    for budget in budgets:
        automl=AutoML();started=time.perf_counter()
        automl.fit(X_train=xt,y_train=train.label_net_flow_ratio_pct.to_numpy(),task="regression",metric="mae",time_budget=int(budget),max_iter=80,estimator_list=["lgbm","xgboost","rf","extra_tree"],eval_method="holdout",split_type="time",seed=42,verbose=0)
        elapsed=time.perf_counter()-started;pred=automl.predict(xv);latency=[]
        for _ in range(30):
            t=time.perf_counter();automl.predict(xv[:1]);latency.append((time.perf_counter()-t)*1000)
        path=root/f"models/automl/flaml_budget_{budget}s.joblib";path.parent.mkdir(parents=True,exist_ok=True);joblib.dump({"preprocessor":preprocess,"automl":automl,"features":cols},path)
        scores.append({"budget_seconds":budget,"estimator":automl.best_estimator,"best_config":automl.best_config,"validation_mae_ratio_pct_points":float(mean_absolute_error(val.label_net_flow_ratio_pct,pred)),"train_rows":len(train),"validation_rows":len(val),"fit_wall_seconds":elapsed,"inference_p50_ms":float(pd.Series(latency).median()),"model_size_bytes":path.stat().st_size,"path":str(path.relative_to(root))})
    result={"selection":"lowest external chronological validation MAE; test is not read","budgets_seconds":list(budgets),"results":scores}
    out=root/"reports/flaml_leaderboard.json";out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    try:
        import mlflow
        mlflow.set_tracking_uri(f"sqlite:///{(root/'mlflow.db').as_posix()}");experiment=mlflow.set_experiment("FundFlow-Regression")
        for score in scores:
            with mlflow.start_run(experiment_id=experiment.experiment_id,run_name=f"FLAML-{score['budget_seconds']}s"):
                mlflow.log_params({"automl":"FLAML","time_budget_seconds":score["budget_seconds"],"estimator":score["estimator"],"seed":42,"validation_period":"2024-2025"})
                mlflow.log_metric("validation_mae_ratio_pct_points",score["validation_mae_ratio_pct_points"]);mlflow.log_metric("fit_wall_seconds",score["fit_wall_seconds"]);mlflow.log_metric("inference_p50_ms",score["inference_p50_ms"]);mlflow.log_metric("model_size_bytes",score["model_size_bytes"])
                mlflow.log_artifact(str(root/score["path"]),artifact_path="flaml_model")
                mlflow.log_artifact(str(out),artifact_path="reports")
    except ImportError:
        pass
    return result


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path.cwd());p.add_argument("--budgets",type=int,nargs="+",default=[5,15,30]);a=p.parse_args();print(json.dumps(run_automl(a.root,tuple(a.budgets)),ensure_ascii=False,indent=2))
