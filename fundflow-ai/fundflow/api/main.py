from __future__ import annotations

import os
import hashlib
import hmac
import json
import uuid
import time
from datetime import datetime, timezone
from functools import lru_cache
from datetime import date
from pathlib import Path

import pandas as pd
import joblib
from fastapi import FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field

from fundflow.data.features import build_features
from fundflow.ml.automl import load_regression_model

app = FastAPI(title="FundFlow AI", description="API expérimentale d'analyse des flux agrégés OPCVM AMMC", version="0.1.0")


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    date: date
    category: str = Field(min_length=2, max_length=80)


@app.get("/health")
def health(): return {"status": "ok", "service": "fundflow-api"}


@app.get("/ready")
def ready():
    path=Path(os.getenv("FUNDFLOW_DATA", "data/processed/opcvm_weekly.parquet"))
    if not path.exists(): raise HTTPException(503,"Dataset préparé indisponible")
    return {"status":"ready","dataset":str(path)}


@app.get("/api/v1/categories")
def categories():
    path=Path(os.getenv("FUNDFLOW_DATA", "data/processed/opcvm_weekly.parquet"))
    if not path.exists(): raise HTTPException(503,"Dataset préparé indisponible")
    frame=pd.read_parquet(path)
    return {"categories":sorted(frame.category.dropna().unique().tolist())}


@app.get("/api/v1/market/overview")
def market_overview():
    path=Path(os.getenv("FUNDFLOW_DATA", "data/processed/opcvm_weekly.parquet"))
    if not path.exists(): raise HTTPException(503,"Dataset préparé indisponible")
    df=pd.read_parquet(path);latest=df.date.max();current=df[df.date==latest]
    return {"date":pd.Timestamp(latest).date().isoformat(),"categories":int(current.category.nunique()),
            "fund_count":int(current.fund_count.sum()),"net_assets_mad":float(current.net_assets_mad.sum()),
            "net_subscriptions_mad":float(current.subscriptions_mad.sum(min_count=1)) if current.subscriptions_mad.notna().any() else None,
            "net_redemptions_mad":float(current.redemptions_mad.sum(min_count=1)) if current.redemptions_mad.notna().any() else None,
            "net_flow_mad":float((current.subscriptions_mad-current.redemptions_mad).sum(min_count=1)) if current.subscriptions_mad.notna().any() else None,
            "by_category":current[["category","net_assets_mad","fund_count","market_share_pct"]].to_dict(orient="records")}


@app.get("/api/v1/market/history")
def market_history(category: str | None = None, limit: int = Query(default=80, ge=1, le=2000)):
    path=Path(os.getenv("FUNDFLOW_DATA", "data/processed/opcvm_weekly.parquet"))
    if not path.exists(): raise HTTPException(503,"Dataset préparé indisponible")
    df=pd.read_parquet(path)
    if category: df=df[df.category==category]
    df=df.sort_values(["date","category"]).tail(limit)
    for c in ("date",): df[c]=pd.to_datetime(df[c]).dt.strftime("%Y-%m-%d")
    return {"rows":df[[c for c in ("date","category","net_assets_mad","subscriptions_mad","redemptions_mad","asset_weekly_pct") if c in df]].where(pd.notna(df),None).to_dict(orient="records")}


@lru_cache(maxsize=1)
def _artifacts():
    root=Path(os.getenv("FUNDFLOW_ROOT", "."))
    meta=json.loads((root/"models/experiments/validation_metrics.json").read_text(encoding="utf-8"))
    gate=json.loads((root/"reports/quality_gate.json").read_text(encoding="utf-8")) if (root/"reports/quality_gate.json").exists() else None
    chosen=gate["selected_models"] if gate else None
    reg_name=chosen["regression"] if chosen else min((x for x in meta["results"] if x["task"]=="regression"),key=lambda x:x["mae"])["name"]
    cls_name=chosen["classification"] if chosen else max((x for x in meta["results"] if x["task"]=="classification"),key=lambda x:x["roc_auc"] or -1)["name"]
    risk_name=chosen["risk"] if chosen else next((x["name"] for x in meta["results"] if x["task"]=="exceptional_outflow"),None)
    directory=root/"models/experiments"
    reg_path=(root/"models/automl"/f"{reg_name}.joblib") if reg_name.startswith("flaml_budget_") else directory/f"{reg_name}.joblib"
    files={"regression":reg_path,"classification":directory/f"{cls_name}.joblib"}
    if risk_name: files["risk"]=directory/"random_forest_risk.joblib"
    models={key:joblib.load(path) for key,path in files.items() if key!="regression"}
    models["regression"]=load_regression_model(root,reg_name)
    digest=hashlib.sha256()
    for path in files.values(): digest.update(path.read_bytes())
    return root,meta,models,digest.hexdigest()[:16]


def require_key(x_api_key: str | None):
    expected=os.getenv("FUNDFLOW_API_KEY","")
    if not expected:
        raise HTTPException(503,"Clé API non configurée")
    if not x_api_key or not hmac.compare_digest(x_api_key,expected):
        raise HTTPException(401,"Authentification requise")


def run_prediction(body: PredictionRequest, overrides=None, explain=None):
    started=time.perf_counter()
    try:
        root,meta,models,version=_artifacts()
        frame=pd.read_parquet(root/"data/processed/opcvm_weekly.parquet")
    except FileNotFoundError as exc:
        raise HTTPException(503,"Données ou modèle évalué indisponible") from exc
    frame["date"]=pd.to_datetime(frame.date)
    observed=frame[(frame.date==pd.Timestamp(body.date)) & (frame.category==body.category)]
    if observed.empty: raise HTTPException(404,"Aucune observation publiée pour cette date et catégorie")
    train_end = pd.Timestamp(meta["split"]["train_end"])
    domain = frame[(frame.category == body.category) & (frame.date <= min(train_end, pd.Timestamp(body.date)))]
    warnings = []
    for name, value in (overrides or {}).items():
        reference = domain[name].dropna()
        if not reference.empty and not reference.min() <= value <= reference.max():
            warnings.append(name)
        frame.loc[observed.index, name] = value
    features=build_features(frame)
    row=features[(features.date==pd.Timestamp(body.date)) & (features.category==body.category)].tail(1)
    columns=meta["features"]+["category"]
    x=row[columns]
    ratio=float(models["regression"].predict(x)[0])
    outflow_score=float(models["classification"].predict_proba(x)[0,1])
    risk_score=float(models["risk"].predict_proba(x)[0,1]) if "risk" in models else None
    decision="sortie exceptionnelle potentielle" if risk_score is not None and risk_score>=0.5 else ("sortie nette attendue" if outflow_score>=0.5 else "entrée nette attendue")
    assets=float(row.net_assets_mad.iloc[0]); source_hash=str(row.source_sha256.iloc[0])
    result = {"request_id":str(uuid.uuid4()),"observation_date":body.date.isoformat(),"target_date":(body.date+pd.Timedelta(days=7)).isoformat(),"category":body.category,
            "predicted_net_flow_ratio_pct":ratio,"predicted_net_flow_mad":ratio*assets/100,"direction":"sortie" if outflow_score>=0.5 else "entrée ou neutre",
            "outflow_score_uncalibrated":outflow_score,"exceptional_outflow_score_uncalibrated":risk_score,"decision":decision,
            "model_version":version,"model_run_id":None,"source_sha256":source_hash,"created_at":datetime.now(timezone.utc).isoformat(),
            "latency_ms":round((time.perf_counter()-started)*1000,3),"notice":"Indicateur expérimental agrégé; score non calibré, aucune recommandation d'investissement."}
    if overrides:
        result.update({"hypothetical": True, "overrides": overrides, "outside_train_range": warnings,
                       "derived": {name: float(row[name].iloc[0]) if pd.notna(row[name].iloc[0]) else None
                                   for name in ("net_flow_mad", "net_flow_ratio_pct", "gross_flow_mad", "assets_per_fund_mad")}})
    if explain:
        from fundflow.api.lab import explain_regression
        result["explanation"] = explain_regression(explain, models["regression"], x, features, columns, train_end)
    return result


@app.post("/api/v1/predict")
def predict(body: PredictionRequest, x_api_key: str | None = Header(default=None)):
    require_key(x_api_key)
    return run_prediction(body)


from fundflow.api.lab import install_lab_routes

install_lab_routes(app, PredictionRequest, require_key, run_prediction, _artifacts)
