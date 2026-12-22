from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import f1_score, mean_absolute_error, mean_squared_error, precision_score, r2_score, recall_score, roc_auc_score
from fundflow.ml.quality_gate import evaluate_gate
from fundflow.ml.automl import load_regression_model


def evaluate(root: Path) -> dict:
    root=Path(root); val=json.loads((root/"models/experiments/validation_metrics.json").read_text(encoding="utf-8"))
    gate=evaluate_gate(val,root=root)
    test=pd.read_parquet(root/"data/splits/test.parquet")
    numeric=val["features"]
    test=test.dropna(subset=["label_net_flow_ratio_pct"])
    chosen_reg=gate["selected_models"]["regression"]
    import joblib
    model=load_regression_model(root,chosen_reg)
    x=test[numeric+["category"]];pred=model.predict(x);y=test.label_net_flow_ratio_pct
    results={"regression":{"selected_by":"lowest validation MAE among models passing validation quality gate","model":chosen_reg,"n":int(len(test)),"mae":float(mean_absolute_error(y,pred)),"rmse":float(mean_squared_error(y,pred)**0.5),"r2":float(r2_score(y,pred)) if len(test)>1 else None}}
    classification=next(x for x in val["results"] if x.get("name")==gate["selected_models"]["classification"])
    model=joblib.load(root/f"models/experiments/{classification['name']}.joblib")
    cls=test.dropna(subset=["label_outflow"]);prob=model.predict_proba(cls[numeric+["category"]])[:,1];truth=cls.label_outflow.astype(int);predicted=prob>=0.5
    results["classification"]={"selected_by":"highest validation ROC-AUC","model":classification["name"],"n":int(len(cls)),"threshold":0.5,"f1":float(f1_score(truth,predicted,zero_division=0)),"precision":float(precision_score(truth,predicted,zero_division=0)),"recall":float(recall_score(truth,predicted,zero_division=0)),"roc_auc":float(roc_auc_score(truth,prob)) if truth.nunique()>1 else None}
    risk=next((x for x in val["results"] if x.get("name")==gate["selected_models"]["risk"]),None)
    if risk:
        model=joblib.load(root/"models/experiments/random_forest_risk.joblib")
        rt=test.dropna(subset=["label_net_flow_ratio_pct"]);rp=model.predict_proba(rt[numeric+["category"]])[:,1];ry=rt.label_exceptional_outflow.astype(int);rpred=rp>=.5
        results["exceptional_outflow"]={"selected_by":"single prespecified train-quantile Random Forest","model":"random_forest_risk","n":int(len(rt)),"threshold":.5,"f1":float(f1_score(ry,rpred,zero_division=0)),"precision":float(precision_score(ry,rpred,zero_division=0)),"recall":float(recall_score(ry,rpred,zero_division=0)),"threshold_quantile_train_only":risk["quantile"]}
    report={"evaluation":"independent chronological holdout; no tuning on test","test_period":"2026 onward; observation and target dates both in test","source_sha256_manifest":"data/reference/download_manifest.json","results":results}
    path=root/"reports/test_metrics.json";path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    return report


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path.cwd());a=p.parse_args();print(json.dumps(evaluate(a.root),ensure_ascii=False,indent=2))
