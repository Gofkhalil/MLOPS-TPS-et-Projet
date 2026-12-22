from pathlib import Path

import pandas as pd
from fairlearn.metrics import MetricFrame, false_negative_rate, false_positive_rate, selection_rate
from sklearn.metrics import precision_score, recall_score


def category_robustness(root: Path) -> dict:
    root=Path(root);df=pd.read_parquet(root/"data/splits/test.parquet").dropna(subset=["label_outflow"])
    meta=__import__("json").loads((root/"models/experiments/validation_metrics.json").read_text(encoding="utf-8"))
    gate=__import__("json").loads((root/"reports/quality_gate.json").read_text(encoding="utf-8"))
    name=gate["selected_models"]["classification"]
    model=__import__("joblib").load(root/f"models/experiments/{name}.joblib")
    x=df[meta["features"]+["category"]];y=df.label_outflow.astype(int);pred=(model.predict_proba(x)[:,1]>=.5).astype(int)
    metrics={"precision":precision_score,"recall":recall_score,"false_positive_rate":false_positive_rate,"false_negative_rate":false_negative_rate,"alert_rate":selection_rate}
    mf=MetricFrame(metrics=metrics,y_true=y,y_pred=pred,sensitive_features=df.category)
    return {"test_n":len(df),"model":name,"threshold":.5,"groups":"financial OPCVM categories, not protected demographic groups","by_category":mf.by_group.to_dict(orient="index"),"overall":mf.overall.to_dict(),"note":"Small per-category test counts make rates unstable."}
