from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (f1_score, mean_absolute_error, mean_squared_error, precision_score, r2_score, recall_score, roc_auc_score)
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder

from fundflow.data.features import assert_causal_features

NON_FEATURES = {"date", "category", "target_date", "future_net_flow_mad", "label_net_flow_ratio_pct", "label_outflow", "subscriptions_mad", "redemptions_mad", "net_flow_mad"}


def temporal_masks(frame: pd.DataFrame, params: dict[str, Any]) -> dict[str, pd.Series]:
    d = pd.to_datetime(frame.date)
    target = pd.to_datetime(frame.target_date, errors="coerce")
    split = params["split"]
    train_end = pd.Timestamp(split["train_end"])
    val_start, val_end = pd.Timestamp(split["validation_start"]), pd.Timestamp(split["validation_end"])
    test_start = pd.Timestamp(split["test_start"])
    return {"train": (d <= train_end) & (target <= train_end),
            "validation": d.between(val_start, val_end) & target.between(val_start, val_end),
            "test": (d >= test_start) & target.ge(test_start)}


def train_baselines(labelled: pd.DataFrame, params: dict[str, Any], output: Path) -> dict[str, Any]:
    """Compare deux régressions et deux classifieurs; modèles non promus automatiquement."""
    output.mkdir(parents=True, exist_ok=True)
    masks = temporal_masks(labelled, params)
    feats = [c for c in labelled.select_dtypes(include="number").columns if c not in NON_FEATURES and not c.startswith("label_")]
    categorical = ["category"]
    assert_causal_features(feats)
    train = labelled.loc[masks["train"] & labelled.label_net_flow_ratio_pct.notna()]
    val = labelled.loc[masks["validation"] & labelled.label_net_flow_ratio_pct.notna()]
    if len(train) < 10 or len(val) < 1: raise ValueError("Données insuffisantes pour un entraînement temporel honnête")
    x_train, x_val = train[feats + categorical], val[feats + categorical]
    y_train, y_val = train.label_net_flow_ratio_pct, val.label_net_flow_ratio_pct
    reports = []
    def pipeline(estimator):
        numeric_pipeline=make_pipeline(SimpleImputer(strategy="median",add_indicator=True),StandardScaler())
        preprocess=ColumnTransformer([("numeric",numeric_pipeline,feats),
                                      ("category",OneHotEncoder(handle_unknown="ignore"),categorical)])
        return make_pipeline(preprocess,estimator)
    def latency_p50(model, sample, probability=False):
        values=[]
        for _ in range(30):
            t=time.perf_counter()
            model.predict_proba(sample.iloc[:1]) if probability else model.predict(sample.iloc[:1])
            values.append((time.perf_counter()-t)*1000)
        return float(pd.Series(values).median())
    regressors = {"ridge": Ridge(alpha=10.0), "random_forest": RandomForestRegressor(n_estimators=250, min_samples_leaf=2, random_state=42, n_jobs=-1), "hist_gradient_boosting": HistGradientBoostingRegressor(random_state=42)}
    for name, estimator in regressors.items():
        model = pipeline(estimator)
        t0=time.perf_counter(); model.fit(x_train,y_train); elapsed=time.perf_counter()-t0
        pred=model.predict(x_val)
        model_path=output/f"{name}.joblib";import joblib;joblib.dump(model,model_path)
        reports.append({"task":"regression","name":name,"train_rows":len(train),"validation_rows":len(val),"mae":float(mean_absolute_error(y_val,pred)),"rmse":float(mean_squared_error(y_val,pred)**0.5),"r2":float(r2_score(y_val,pred)) if len(val)>1 else None,"fit_seconds":elapsed,"inference_p50_ms":latency_p50(model,x_val),"model_size_bytes":model_path.stat().st_size})
    cls_train=train.loc[train.label_outflow.notna()]; cls_val=val.loc[val.label_outflow.notna()]
    persistence=val.net_flow_ratio_pct
    reports.append({"task":"regression_baseline","name":"current_flow_persistence","validation_rows":int(persistence.notna().sum()),"mae":float(mean_absolute_error(y_val.loc[persistence.notna()],persistence.dropna())),"rmse":float(mean_squared_error(y_val.loc[persistence.notna()],persistence.dropna())**0.5)})
    if cls_train.label_outflow.nunique() > 1 and len(cls_val):
        for name, estimator in {"logistic":LogisticRegression(max_iter=2000,class_weight="balanced"),"random_forest_classifier":RandomForestClassifier(n_estimators=250,min_samples_leaf=2,class_weight="balanced",random_state=42,n_jobs=-1)}.items():
            model=pipeline(estimator)
            t0=time.perf_counter();model.fit(cls_train[feats+categorical],cls_train.label_outflow.astype(int));elapsed=time.perf_counter()-t0
            prob=model.predict_proba(cls_val[feats+categorical])[:,1]; pred=prob>=0.5; y=cls_val.label_outflow.astype(int)
            model_path=output/f"{name}.joblib";import joblib;joblib.dump(model,model_path)
            reports.append({"task":"classification","name":name,"train_rows":len(cls_train),"validation_rows":len(cls_val),"f1":float(f1_score(y,pred,zero_division=0)),"precision":float(precision_score(y,pred,zero_division=0)),"recall":float(recall_score(y,pred,zero_division=0)),"roc_auc":float(roc_auc_score(y,prob)) if y.nunique()>1 else None,"always_positive_f1":float(f1_score(y,pd.Series(1,index=y.index),zero_division=0)),"fit_seconds":elapsed,"inference_p50_ms":latency_p50(model,cls_val[feats+categorical],probability=True),"model_size_bytes":model_path.stat().st_size})
    # Train-only, category-specific lower-tail threshold for the exceptional-outflow target.
    risk_quantile=float(params.get("model",{}).get("risk_quantile",0.10))
    train_thresholds=train.groupby("category").label_net_flow_ratio_pct.quantile(risk_quantile).to_dict()
    labelled["label_exceptional_outflow"]=[int(pd.notna(y) and category in train_thresholds and y <= train_thresholds[category]) for category,y in zip(labelled.category,labelled.label_net_flow_ratio_pct)]
    risk_train=labelled.loc[masks["train"] & labelled.label_net_flow_ratio_pct.notna()]
    risk_val=labelled.loc[masks["validation"] & labelled.label_net_flow_ratio_pct.notna()]
    if risk_train.label_exceptional_outflow.nunique()>1 and len(risk_val):
        estimator=RandomForestClassifier(n_estimators=250,min_samples_leaf=2,class_weight="balanced",random_state=42,n_jobs=-1)
        model=pipeline(estimator)
        started=time.perf_counter();model.fit(risk_train[feats+categorical],risk_train.label_exceptional_outflow.astype(int));elapsed=time.perf_counter()-started
        prob=model.predict_proba(risk_val[feats+categorical])[:,1];pred=prob>=0.5;y=risk_val.label_exceptional_outflow.astype(int)
        model_path=output/"random_forest_risk.joblib";import joblib;joblib.dump(model,model_path)
        reports.append({"task":"exceptional_outflow","name":"random_forest_risk","quantile":risk_quantile,"category_thresholds_train_only":{str(k):float(v) for k,v in train_thresholds.items()},"train_rows":len(risk_train),"validation_rows":len(risk_val),"f1":float(f1_score(y,pred,zero_division=0)),"always_positive_f1":float(f1_score(y,pd.Series(1,index=y.index),zero_division=0)),"precision":float(precision_score(y,pred,zero_division=0)),"recall":float(recall_score(y,pred,zero_division=0)),"fit_seconds":elapsed,"inference_p50_ms":latency_p50(model,risk_val[feats+categorical],probability=True),"model_size_bytes":model_path.stat().st_size})
    result={"source":"local AMMC dataset; see data/reference/download_manifest.json","split":{"train_end":params["split"]["train_end"],"validation":[params["split"]["validation_start"],params["split"]["validation_end"]]},"features":feats,"results":reports}
    (output/"validation_metrics.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result
