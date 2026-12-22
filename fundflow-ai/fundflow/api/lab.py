"""Bounded historical inference, scenarios and chronological evaluation."""

from datetime import date
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from fastapi import Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sklearn import metrics

from fundflow.data.features import build_exact_horizon_labels, build_features


class Overrides(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    subscriptions_mad: float | None = Field(default=None, ge=0, le=1e15)
    redemptions_mad: float | None = Field(default=None, ge=0, le=1e15)
    fund_count: int | None = Field(default=None, ge=1, le=100000)


class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid")
    category: str = Field(min_length=2, max_length=80)
    date: date
    overrides: Overrides = Field(default_factory=Overrides)
    mode: Literal["historical", "manual", "whatif"] = "historical"
    explain: Literal["shap", "lime"] | None = None

    @model_validator(mode="after")
    def validate_mode(self):
        supplied = bool(self.overrides.model_dump(exclude_none=True))
        if supplied != (self.mode != "historical"):
            raise ValueError("Les scénarios exigent au moins une valeur modifiée.")
        return self


class Batch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rows: list[Scenario] = Field(min_length=1, max_length=20)


class Backtest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    category: str = Field(min_length=2, max_length=80)
    start: date
    end: date
    model: Literal["regression", "classification", "risk"] = "regression"

    @model_validator(mode="after")
    def validate_window(self):
        if self.end < self.start or (self.end - self.start).days > 366:
            raise ValueError("Choisis une fenêtre chronologique de 366 jours maximum.")
        return self


def explain_regression(method, model, x, features, columns, train_end):
    numeric = columns[:-1]
    category = x.category.iloc[0]
    # Use history no later than the observation, within the training window.
    observed_index = x.index[0]
    cutoff = min(train_end, features.loc[observed_index, "date"])
    train = features.loc[(features.category == category) & (features.date <= cutoff), numeric]
    if len(train) < 3:
        return {"method": method, "available": False, "reason": "Référence d’entraînement insuffisante."}
    background = train.sample(min(32, len(train)), random_state=42)

    def predict(values):
        frame = pd.DataFrame(values, columns=numeric)
        frame["category"] = category
        return model.predict(frame[columns])

    try:
        if method == "shap":
            import shap
            explainer = shap.Explainer(predict, background, algorithm="permutation", seed=42)
            spectrum = explainer(x[numeric], max_evals=(2 * len(numeric) + 1) * 3, silent=True)
            base = float(spectrum.base_values[0])
            values = spectrum.values[0]
            return {"method": method, "available": True, "baseline": base,
                    "prediction": base + float(values.sum()),
                    "contributions": [{"name": name, "value": float(value)} for name, value in
                                      sorted(zip(numeric, values), key=lambda pair: -abs(pair[1]))]}
        if x[numeric].isna().any(axis=None):
            return {"method": method, "available": False,
                    "reason": "LIME ne peut pas reproduire cette entrée avec ses variables manquantes."}
        from lime.lime_tabular import LimeTabularExplainer
        reference = background.fillna(train.median()).dropna(axis=1)
        active = list(reference.columns)
        if not active:
            return {"method": method, "available": False, "reason": "Référence LIME insuffisante."}

        def predict_local(values):
            filled = pd.DataFrame(values, columns=active).reindex(columns=numeric)
            for name in set(numeric) - set(active):
                filled[name] = x[name].iloc[0]
            return predict(filled)

        lime = LimeTabularExplainer(reference.to_numpy(), feature_names=active, mode="regression", random_state=42)
        local = lime.explain_instance(x[active].iloc[0].to_numpy(), predict_local,
                                      num_features=min(8, len(active)), num_samples=500)
        return {"method": method, "available": True, "fidelity": float(local.score),
                "contributions": [{"name": name, "value": float(value)} for name, value in local.as_list()]}
    except (ImportError, ValueError, TypeError, RuntimeError) as exc:
        return {"method": method, "available": False, "reason": f"Explication indisponible ({type(exc).__name__})."}


def _backtest(body, artifacts):
    root, meta, models, version = artifacts()
    raw = pd.read_parquet(Path(root) / "data/processed/opcvm_weekly.parquet")
    subset = raw.loc[raw.category == body.category].copy()
    if subset.empty:
        raise HTTPException(404, "Catégorie inconnue.")
    frame = build_exact_horizon_labels(build_features(subset))
    test_start = pd.Timestamp(meta["split"]["validation"][1]) + pd.Timedelta(days=1)
    if pd.Timestamp(body.start) < test_start:
        raise HTTPException(422, "La fenêtre doit commencer en 2026 ou après, sur le test indépendant.")
    rows = frame.loc[frame.date.between(pd.Timestamp(body.start), pd.Timestamp(body.end)) &
                     frame.target_date.notna() & frame.future_net_flow_mad.notna()].copy()
    if rows.empty:
        raise HTTPException(422, "Aucune cible publiée à la date exacte J+7 dans cette fenêtre.")
    x = rows[meta["features"] + ["category"]]
    if body.model == "regression":
        true = rows.label_net_flow_ratio_pct.to_numpy(dtype=float)
        predicted = models["regression"].predict(x)
        report = {"MAE": metrics.mean_absolute_error(true, predicted),
                  "RMSE": metrics.mean_squared_error(true, predicted) ** 0.5,
                  "R²": metrics.r2_score(true, predicted) if len(true) > 1 and np.ptp(true) > 0 else None}
        unit = "Ratio de flux net (%)"
    else:
        if body.model not in models:
            raise HTTPException(503, "Modèle indisponible.")
        if body.model == "risk":
            thresholds = next((v.get("category_thresholds_train_only", {}) for v in meta["results"]
                               if v.get("task") == "exceptional_outflow"), {})
            if body.category not in thresholds:
                raise HTTPException(422, "Seuil de risque d’entraînement indisponible.")
            true = (rows.label_net_flow_ratio_pct < thresholds[body.category]).astype(int)
        else:
            true = rows.label_outflow.astype(int)
        predicted = models[body.model].predict_proba(x)[:, 1]
        decision = predicted >= .5
        both = len(set(true)) == 2
        report = {"Exactitude": metrics.accuracy_score(true, decision),
                  "Précision": metrics.precision_score(true, decision, zero_division=0),
                  "Rappel": metrics.recall_score(true, decision, zero_division=0),
                  "F1": metrics.f1_score(true, decision, zero_division=0),
                  "ROC-AUC": metrics.roc_auc_score(true, predicted) if both else None,
                  "PR-AUC (AP)": metrics.average_precision_score(true, predicted) if both else None}
        unit = "Score prédit et classe observée (0/1)"
        report["Matrice de confusion"] = metrics.confusion_matrix(true, decision, labels=[0, 1]).tolist()
    return {"category": body.category, "model": body.model, "version": version,
            "unit": unit, "metrics": report, "n": len(rows),
            "rows": [{"date": day.date().isoformat(), "target": target.date().isoformat(),
                      "observed": float(actual), "predicted": float(prediction)}
                     for day, target, actual, prediction in zip(rows.date, rows.target_date, true, predicted)]}


def install_lab_routes(app, prediction_request, require_key, run, artifacts):
    def execute(body):
        base = prediction_request(date=body.date, category=body.category)
        changed = body.overrides.model_dump(exclude_none=True)
        result = run(base, changed, body.explain)
        if body.mode == "whatif":
            result["baseline"] = run(base, explain=body.explain)
        return result

    @app.post("/api/v1/lab/predict")
    def scenario(body: Scenario, x_api_key: str | None = Header(default=None)):
        require_key(x_api_key)
        return execute(body)

    @app.post("/api/v1/lab/batch")
    def batch(body: Batch, x_api_key: str | None = Header(default=None)):
        require_key(x_api_key)
        results = []
        for index, item in enumerate(body.rows, start=1):
            if item.explain:
                raise HTTPException(422, "L’explicabilité est réservée aux demandes individuelles.")
            try:
                results.append({"line": index, "result": execute(item)})
            except HTTPException as exc:
                results.append({"line": index, "error": exc.detail})
        return {"rows": results}

    @app.post("/api/v1/lab/backtest")
    def backtest(body: Backtest, x_api_key: str | None = Header(default=None)):
        require_key(x_api_key)
        return _backtest(body, artifacts)
