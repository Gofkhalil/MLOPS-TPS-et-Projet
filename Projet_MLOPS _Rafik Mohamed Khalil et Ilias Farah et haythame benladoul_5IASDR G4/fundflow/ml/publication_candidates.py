"""Temporal comparison and refit on matured AMMC publications."""

import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import yaml
from sklearn.base import clone
from sklearn.metrics import f1_score, mean_absolute_error, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline

from fundflow.data.features import build_exact_horizon_labels, build_features


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(path)


def split_publications(history, fresh, window):
    dates = sorted(fresh.date.unique())
    first = dates[-min(window, len(dates))]
    earlier = fresh.loc[fresh.target_date < first]
    return pd.concat([history, earlier]), fresh.loc[fresh.date >= first], pd.concat([history, fresh])


def metrics(task, y, scores):
    if task == "regression":
        return {"mae": float(mean_absolute_error(y, scores))}
    predicted = scores >= 0.5
    return {
        "roc_auc": float(roc_auc_score(y, scores)) if y.nunique() == 2 else None,
        "f1": float(f1_score(y, predicted, zero_division=0)),
        "precision": float(precision_score(y, predicted, zero_division=0)),
        "recall": float(recall_score(y, predicted, zero_division=0)),
        "positives": int(y.sum()),
    }


def prediction(model, task, frame):
    return model.predict(frame) if task == "regression" else model.predict_proba(frame)[:, 1]


def previous_forecast(workspace, digest, validation):
    latest = workspace / "latest.json"
    if latest.exists():
        receipt = read_json(latest)
        previous = workspace / "candidates" / receipt["fingerprint"]
        if receipt["fingerprint"] != digest and receipt["decision"] != "waiting_for_labels":
            cutoff = pd.Timestamp(read_json(previous / "comparison.json")["validation_target_to"])
            unseen = validation.loc[validation.date >= cutoff]
            if not unseen.empty:
                return previous, unseen
    return None, validation.iloc[:0]


def compare_and_refit(project: Path, workspace: Path, digest: str, output: Path):
    report_path = output / "comparison.json"
    if report_path.exists():
        return read_json(report_path)
    output.mkdir(parents=True, exist_ok=True)
    params = yaml.safe_load((project / "params.yaml").read_text(encoding="utf-8"))
    quality = read_json(project / "reports/quality_gate.json")
    training = read_json(project / "models/experiments/validation_metrics.json")
    features = training["features"] + ["category"]
    risk = next(row for row in training["results"] if row["name"] == quality["selected_models"]["risk"])
    thresholds = risk["category_thresholds_train_only"]
    history = pd.concat([pd.read_parquet(project / f"data/splits/{name}.parquet")
                         for name in ("train", "validation")]).dropna(subset=["label_net_flow_ratio_pct"])
    frozen_end = pd.read_parquet(project / "data/processed/opcvm_weekly.parquet", columns=["date"]).date.max()
    live = pd.read_parquet(workspace / "data/processed/opcvm_weekly.parquet")
    labelled = build_exact_horizon_labels(build_features(live), params["data"]["horizon_days"])
    fresh = labelled.loc[(labelled.date >= pd.Timestamp(frozen_end)) &
                         (labelled.target_date > pd.Timestamp(frozen_end))].dropna(subset=["label_net_flow_ratio_pct"])
    report = {"fingerprint": digest, "reference_last_publication": str(pd.Timestamp(frozen_end).date()),
              "new_labelled_rows": len(fresh), "reference_models": quality["selected_models"]}
    if fresh.empty:
        report["decision"] = "waiting_for_labels"
        save_json(report_path, report)
        return report

    policy = params["publication_watch"]
    train, validation, full = split_publications(history, fresh, policy["validation_publications"])
    if train.target_date.max() >= validation.date.min():
        raise ValueError("Chevauchement temporel entre entraînement et comparaison.")
    report.update(validation_rows=len(validation), validation_dates=validation.date.nunique(),
                  validation_from=str(validation.date.min().date()), validation_to=str(validation.date.max().date()),
                  validation_target_to=str(validation.target_date.max().date()), training_rows_before_comparison=len(train),
                  refit_rows=len(full), tasks={})
    evidence = validation[["date", "target_date", "category"]].reset_index(drop=True)
    previous, unseen = previous_forecast(workspace, digest, validation)
    if previous is not None:
        report["previous_candidate_check"] = {"fingerprint": previous.name, "rows": len(unseen),
                                              "first_observation": str(unseen.date.min().date()), "tasks": {}}
    checks = {"enough_publications": report["validation_dates"] >= policy["min_validation_publications"]}
    for task, name in quality["selected_models"].items():
        if task == "regression" and name.startswith("flaml_budget_"):
            from fundflow.ml.automl import FLAMLRegressorBundle

            bundle = joblib.load(project / f"models/automl/{name}.joblib")
            incumbent = FLAMLRegressorBundle(bundle)
            template = make_pipeline(clone(bundle["preprocessor"]), clone(bundle["automl"].model.estimator))
        else:
            incumbent = joblib.load(project / f"models/experiments/{name}.joblib")
            template = clone(incumbent)

        def target(frame):
            if task == "regression":
                return frame.label_net_flow_ratio_pct
            if task == "classification":
                return frame.label_outflow.astype(int)
            bounds = frame.category.map(thresholds)
            if bounds.isna().any():
                raise ValueError("Catégorie sans seuil de risque de référence.")
            return frame.label_net_flow_ratio_pct.le(bounds).astype(int)

        trial = clone(template).fit(train[features], target(train))
        y = target(validation)
        evidence[f"{task}_observed"] = y.to_numpy()
        result = {}
        for role, model in (("reference", incumbent), ("candidate", trial)):
            scores = prediction(model, task, validation[features])
            result[role] = metrics(task, y, scores)
            evidence[f"{task}_{role}"] = scores
        if previous is not None:
            prior_model = joblib.load(previous / f"{task}.joblib")
            forward_scores = prediction(prior_model, task, unseen[features])
            report["previous_candidate_check"]["tasks"][task] = {
                "previous_refit": metrics(task, target(unseen), forward_scores),
                "reference": metrics(task, target(unseen), prediction(incumbent, task, unseen[features])),
            }
            mask = validation.index.isin(unseen.index)
            evidence.loc[mask, f"{task}_previous_refit"] = forward_scores
        primary = {"regression": "mae", "classification": "roc_auc", "risk": "f1"}[task]
        ref, candidate = (result[role][primary] for role in ("reference", "candidate"))
        if task == "regression":
            valid = validation.net_flow_ratio_pct.notna()
            baseline = float(mean_absolute_error(y[valid], validation.loc[valid, "net_flow_ratio_pct"])) if valid.any() else None
            checks["beats_persistence"] = baseline is not None and mean_absolute_error(y[valid], scores[valid]) < baseline
        elif task == "classification":
            baseline = 0.5
            checks["beats_random_auc"] = candidate is not None and candidate > baseline
        else:
            baseline = float(f1_score(y, np.ones(len(y)), zero_division=0))
            checks["beats_always_positive"] = y.nunique() == 2 and candidate > baseline
        checks[f"{task}_vs_reference"] = candidate is not None and ref is not None and (
            candidate <= ref if task == "regression" else candidate >= ref)
        fitted = template.fit(full[features], target(full))
        path = output / f"{task}.joblib"
        joblib.dump(fitted, path)
        reloaded = joblib.load(path)
        sample = validation[features].iloc[:1]
        timings = []
        for _ in range(10):
            start = time.perf_counter()
            predicted = prediction(reloaded, task, sample)
            timings.append(1000 * (time.perf_counter() - start))
        if not np.isfinite(predicted).all():
            raise ValueError(f"Inférence invalide après rechargement du modèle {task}.")
        latency = float(np.median(timings))
        limits = quality["thresholds"]
        checks[f"{task}_size_latency"] = path.stat().st_size <= limits["max_model_size_bytes"] and latency <= limits["max_latency_ms"]
        report["tasks"][task] = {**result, "baseline": baseline, "primary": primary,
                                 "refit_size_bytes": path.stat().st_size, "refit_latency_ms": latency}
    report["checks"] = {key: bool(value) for key, value in checks.items()}
    report["decision"] = ("insufficient_evidence" if not checks["enough_publications"] else
                          "eligible_for_review" if all(checks.values()) else "rejected")
    evidence.to_csv(output / "predictions.csv", index=False)
    save_json(report_path, report)
    return report


def track_comparison(project, output, report):
    from mlflow import MlflowClient

    database = project / "mlflow.db"
    if not database.is_file():
        raise FileNotFoundError(database)
    client = MlflowClient(tracking_uri=f"sqlite:///{database.as_posix()}")
    name = "FundFlow-Veille-AMMC"
    experiment = client.get_experiment_by_name(name)
    experiment_id = experiment.experiment_id if experiment else client.create_experiment(
        name, artifact_location=(output.parent / "mlflow_artifacts").as_uri())
    digest = report["fingerprint"]
    previous = client.search_runs([experiment_id], f"tags.publication_sha256 = '{digest}'", max_results=1)
    run = previous[0] if previous else client.create_run(experiment_id, tags={"publication_sha256": digest},
                                                         run_name=f"publication-{report['validation_target_to']}-{digest[:8]}")
    run_id = run.info.run_id
    if run.info.status != "FINISHED":
        client.set_tag(run_id, "decision", report["decision"])
        for key in ("validation_rows", "validation_dates", "refit_rows", "new_labelled_rows"):
            client.log_param(run_id, key, report[key])
        for task, result in report["tasks"].items():
            client.log_param(run_id, f"{task}_recipe", report["reference_models"][task])
            for role in ("reference", "candidate"):
                for key, value in result[role].items():
                    if value is not None:
                        client.log_metric(run_id, f"{task}.{role}.{key}", value)
            client.log_artifact(run_id, str(output / f"{task}.joblib"), artifact_path="refit")
        for filename in ("comparison.json", "predictions.csv", "manifest.json"):
            client.log_artifact(run_id, str(output / filename))
        client.set_terminated(run_id)
    return run_id
