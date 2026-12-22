"""Generate presentation plots from recorded MLflow validation runs."""
from __future__ import annotations

import json
from pathlib import Path
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mlflow import MlflowClient


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation" / "public" / "figures"
TRACKING = f"sqlite:///{(ROOT / 'mlflow.db').as_posix()}"
EXPERIMENT_NAMES = ("FundFlow-Regression", "FundFlow-Classification", "FundFlow-Risk")


def unique_runs(client: MlflowClient, experiment_id: str) -> list:
    runs = client.search_runs([experiment_id], order_by=["attributes.start_time DESC"], max_results=200)
    latest: dict[str, object] = {}
    for run in runs:
        if run.info.status == "FINISHED":
            latest.setdefault(run.info.run_name or run.info.run_id, run)
    return list(latest.values())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    client = MlflowClient(tracking_uri=TRACKING)
    experiments = {e.name: e for e in client.search_experiments()}
    data: dict[str, list[dict]] = {}
    for name in EXPERIMENT_NAMES:
        exp = experiments.get(name)
        if exp is None:
            raise RuntimeError(f"Missing MLflow experiment: {name}")
        data[name] = [
            {"run_id": r.info.run_id, "run_name": r.info.run_name or r.info.run_id,
             "metrics": r.data.metrics, "tags": r.data.tags,
             "start_time": r.info.start_time}
            for r in unique_runs(client, exp.experiment_id)
        ]

    reg_by_model: dict[str, tuple[str, float, str]] = {}
    for run in data["FundFlow-Regression"]:
        metrics = run["metrics"]
        value = metrics.get("validation_mae_ratio_pct_points", metrics.get("mae"))
        if value is not None and metrics.get("validation_rows", 540) == 540:
            name = run["run_name"]
            budget = re.search(r"(\d+)\s*s\b", name.lower()) if "flaml" in name.lower() else None
            key = f"FLAML {budget.group(1)}s" if budget else name.lower().replace("_", " ")
            reg_by_model.setdefault(key, (key, float(value), run["run_id"]))
    reg = list(reg_by_model.values())
    if not reg:
        raise RuntimeError("No regression validation MAE recorded in MLflow")
    reg.sort(key=lambda x: x[1])

    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": "#eef4ff", "axes.labelcolor": "#a9b7cd", "xtick.color": "#c4cede", "ytick.color": "#c4cede"})
    fig, axes = plt.subplots(1, 3, figsize=(15, 6.2), facecolor="#070b14", gridspec_kw={"width_ratios": [1.15, 1, 1]})
    fig.suptitle("Mesures de validation enregistrées dans MLflow", color="#eef4ff", fontsize=19, fontweight="bold", x=.06, ha="left", y=.96)
    fig.text(.06, .90, "Séparation temporelle · validation 2024–2025 · données AMMC", color="#35e0bd", fontsize=10)

    ax = axes[0]
    names = [x[0] for x in reg]
    vals = [x[1] for x in reg]
    bars = ax.barh(names, vals, color=["#35e0bd" if "FLAML" in n else "#4f8cff" for n in names], height=.58)
    ax.invert_yaxis(); ax.set_title("Régression · MAE ↓", loc="left", color="#eef4ff", fontsize=12, pad=14)
    ax.set_xlabel("Points de pourcentage"); ax.grid(axis="x", color="#22334a", alpha=.7); ax.set_axisbelow(True)
    for bar, val in zip(bars, vals): ax.text(val + max(vals) * .02, bar.get_y() + bar.get_height()/2, f"{val:.2f}", va="center", fontsize=9, color="#eef4ff")

    ax = axes[1]
    cls = data["FundFlow-Classification"]
    cls = [r for r in cls if "f1" in r["metrics"] and "roc_auc" in r["metrics"]]
    x = np.arange(len(cls)); width = .34
    ax.bar(x-width/2, [r["metrics"]["roc_auc"] for r in cls], width, label="ROC-AUC", color="#35e0bd")
    ax.bar(x+width/2, [r["metrics"]["f1"] for r in cls], width, label="F1", color="#4f8cff")
    ax.set_xticks(x, [r["run_name"].replace("_", "\n") for r in cls], fontsize=8)
    ax.set_ylim(0, 1); ax.set_title("Direction · classement", loc="left", color="#eef4ff", fontsize=12, pad=14)
    ax.legend(frameon=False, fontsize=8); ax.grid(axis="y", color="#22334a", alpha=.7); ax.set_axisbelow(True)

    ax = axes[2]
    risk = data["FundFlow-Risk"]
    risk = next((r for r in risk if all(k in r["metrics"] for k in ("f1", "precision", "recall"))), None)
    if risk is None:
        raise RuntimeError("No F1/precision/recall values recorded for risk model")
    keys = ("f1", "precision", "recall")
    vals = [risk["metrics"][k] for k in keys]
    bars = ax.bar(["F1", "Précision", "Rappel"], vals, color=["#35e0bd", "#4f8cff", "#f2a65a"], width=.62)
    ax.set_ylim(0, 1); ax.set_title("Alerte de risque · score faible", loc="left", color="#eef4ff", fontsize=12, pad=14)
    ax.grid(axis="y", color="#22334a", alpha=.7); ax.set_axisbelow(True)
    for bar, val in zip(bars, vals): ax.text(bar.get_x()+bar.get_width()/2, val+.025, f"{val:.2f}", ha="center", fontsize=9, color="#eef4ff")

    for ax in axes:
        ax.set_facecolor("#0d1523")
        for spine in ax.spines.values(): spine.set_color("#22334a")
    fig.text(.06, .045, "Source : métriques de runs MLflow · validation chronologique · résultats expérimentaux, non des recommandations.", color="#8495ad", fontsize=9)
    fig.tight_layout(rect=(.04, .09, .98, .86), w_pad=2.4)
    image = OUT / "mlflow-validation.png"
    fig.savefig(image, dpi=170, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)

    report = {"source": TRACKING, "validation_period": "2024-2025", "experiments": data,
              "figure": str(image.relative_to(ROOT)), "figure_sha256": __import__("hashlib").sha256(image.read_bytes()).hexdigest()}
    report_path = OUT / "mlflow-validation.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    candidate = next((r for r in data["FundFlow-Regression"] if "flaml_budget_15s" == r["run_name"]), None)
    if candidate:
        client.log_artifact(candidate["run_id"], str(image), artifact_path="figures")
        client.log_artifact(candidate["run_id"], str(report_path), artifact_path="figures")
    print(json.dumps({"figure": str(image), "sha256": report["figure_sha256"], "regression_runs": len(reg),
                      "classification_runs": len(cls), "risk_run": risk["run_name"], "logged_to_mlflow": bool(candidate)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
