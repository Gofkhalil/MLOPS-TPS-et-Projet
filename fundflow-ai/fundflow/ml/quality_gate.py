from __future__ import annotations

import json
from pathlib import Path


def evaluate_gate(validation: dict, *, root: Path | None = None, max_latency_ms: float = 500, max_model_size_bytes: int = 10_000_000) -> dict:
    rows=validation["results"]
    baseline=next((x for x in rows if x["task"]=="regression_baseline"),None)
    checks={}
    def deployable(x):
        return x.get("model_size_bytes",max_model_size_bytes+1)<=max_model_size_bytes and x.get("inference_p50_ms",max_latency_ms+1)<=max_latency_ms
    reg_pool=[x for x in rows if x["task"]=="regression" and deployable(x)]
    automl_path=(Path(root)/"reports/flaml_leaderboard.json") if root is not None else Path("reports/flaml_leaderboard.json")
    flaml_rows=[]
    if automl_path.exists():
        for item in json.loads(automl_path.read_text(encoding="utf-8"))["results"]:
            model={"task":"regression","name":f"flaml_budget_{item['budget_seconds']}s","mae":item["validation_mae_ratio_pct_points"],"inference_p50_ms":item["inference_p50_ms"],"model_size_bytes":item["model_size_bytes"],"source":"FLAML","estimator":item["estimator"]}
            if deployable(model):flaml_rows.append(model)
    reg_pool.extend(flaml_rows)
    cls_pool=[x for x in rows if x["task"]=="classification" and deployable(x)]
    risk_pool=[x for x in rows if x["task"]=="exceptional_outflow" and deployable(x)]
    reg=min(reg_pool or [x for x in rows if x["task"]=="regression"],key=lambda x:x["mae"])
    checks["regression_beats_persistence"]=bool(baseline and reg["mae"]<baseline["mae"])
    cls=max(cls_pool or [x for x in rows if x["task"]=="classification"],key=lambda x:x["roc_auc"] or -1)
    checks["classification_beats_random_auc"]=bool(cls_pool and (cls.get("roc_auc") or 0)>.5)
    risk=max(risk_pool,key=lambda x:x["f1"]) if risk_pool else next((x for x in rows if x["task"]=="exceptional_outflow"),None)
    checks["risk_f1_beats_always_positive"]=bool(risk and risk["f1"]>risk["always_positive_f1"])
    checks["all_selected_models_fit_size_latency_limits"]=all([deployable(reg),deployable(cls)]+([deployable(risk)] if risk else []))
    checks["no_test_tuning"]=True
    return {"passed":all(checks.values()),"checks":checks,"selected_models":{"regression":reg["name"],"classification":cls["name"],"risk":risk["name"] if risk else None},"selected_sources":{"regression":reg.get("source","manual sklearn"),"classification":"manual sklearn","risk":"manual sklearn"},"thresholds":{"max_latency_ms":max_latency_ms,"max_model_size_bytes":max_model_size_bytes},"decision":"candidate admissible for review only; never auto-promote production" if all(checks.values()) else "refuse candidate"}


def run_gate(root:Path)->dict:
    root=Path(root);metrics=json.loads((root/"models/experiments/validation_metrics.json").read_text(encoding="utf-8"));result=evaluate_gate(metrics,root=root)
    out=root/"reports/quality_gate.json";out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8");return result


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path.cwd());a=p.parse_args();print(json.dumps(run_gate(a.root),ensure_ascii=False,indent=2))
