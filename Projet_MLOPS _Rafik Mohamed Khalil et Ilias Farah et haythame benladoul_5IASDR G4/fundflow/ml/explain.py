from pathlib import Path

import json
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error
from fundflow.ml.automl import load_regression_model


def selected_regression(root, meta):
    gate_path=Path(root)/"reports/quality_gate.json"
    if gate_path.exists():
        gate=json.loads(gate_path.read_text(encoding="utf-8"))
        if gate.get("selected_models",{}).get("regression"):
            return gate["selected_models"]["regression"]
    return min((x for x in meta["results"] if x["task"]=="regression"),key=lambda x:x["mae"])["name"]


def explain_selected_regressor(root: Path) -> dict:
    root=Path(root);meta=json.loads((root/"models/experiments/validation_metrics.json").read_text(encoding="utf-8"));val=pd.read_parquet(root/"data/splits/validation.parquet").dropna(subset=["label_net_flow_ratio_pct"])
    name=selected_regression(root,meta);model=load_regression_model(root,name)
    X=val[meta["features"]+["category"]];y=val.label_net_flow_ratio_pct
    result=permutation_importance(model,X,y,n_repeats=5,random_state=42,scoring=lambda estimator,features,target:-mean_absolute_error(target,estimator.predict(features)),n_jobs=-1)
    rows=sorted(({"feature":f,"importance_mean":float(v),"importance_std":float(s)} for f,v,s in zip(X.columns,result.importances_mean,result.importances_std)),key=lambda r:r["importance_mean"],reverse=True)
    report={"model":name,"method":"Permutation importance on chronological validation; association, not causation","validation_n":len(X),"features":rows}
    out=root/"reports/permutation_importance.json";out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    return report


def explain_local_regressor(root: Path, observation_date: str, category: str) -> dict:
    import shap
    from fundflow.data.features import build_features
    root=Path(root);meta=json.loads((root/"models/experiments/validation_metrics.json").read_text(encoding="utf-8"));raw=pd.read_parquet(root/"data/processed/opcvm_weekly.parquet")
    feature_frame=build_features(raw);row=feature_frame[(feature_frame.date==pd.Timestamp(observation_date))&(feature_frame.category==category)].tail(1)
    if row.empty:raise ValueError("Observation date/category absent")
    name=selected_regression(root,meta);model=load_regression_model(root,name)
    cols=meta["features"]+["category"];numeric=meta["features"]
    same_category=feature_frame[feature_frame.category==category]
    background=same_category[numeric].sample(min(40,len(same_category)),random_state=42)
    def predict_numeric(values):
        values=pd.DataFrame(values,columns=numeric);values["category"]=category
        return model.predict(values[cols])
    explainer=shap.Explainer(predict_numeric,background,algorithm="permutation")
    values=explainer(row[numeric],max_evals=2*len(numeric)+1)
    contributions=sorted(({"feature":name,"contribution":float(value)} for name,value in zip(numeric,values.values[0])),key=lambda x:abs(x["contribution"]),reverse=True)
    result={"observation_date":observation_date,"category":category,"model":name,"prediction_ratio_pct":float(values.base_values[0]+values.values[0].sum()),"baseline":float(values.base_values[0]),"contributions":contributions,"text":"Contributions locales calculées en gardant la catégorie fixe; association au score, pas causalité.","background_rows":len(background)}
    out=root/"reports/shap_local.json";out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result


def explain_lime_regressor(root: Path, observation_date: str, category: str) -> dict:
    from lime.lime_tabular import LimeTabularExplainer
    from fundflow.data.features import build_features
    root=Path(root);meta=json.loads((root/"models/experiments/validation_metrics.json").read_text(encoding="utf-8"));raw=pd.read_parquet(root/"data/processed/opcvm_weekly.parquet")
    frame=build_features(raw);row=frame[(frame.date==pd.Timestamp(observation_date))&(frame.category==category)].tail(1)
    if row.empty:raise ValueError("Observation date/category absent")
    name=selected_regression(root,meta);model=load_regression_model(root,name)
    numeric=meta["features"];train=pd.read_parquet(root/"data/splits/train.parquet");medians=train[numeric].median();background=train[numeric].fillna(medians)
    explainer=LimeTabularExplainer(background.to_numpy(),feature_names=numeric,mode="regression",random_state=42,discretize_continuous=True)
    def predict(values):
        data=pd.DataFrame(values,columns=numeric);data["category"]=category
        return model.predict(data[numeric+["category"]])
    instance=row[numeric].fillna(medians).iloc[0].to_numpy()
    exp=explainer.explain_instance(instance,predict,num_features=min(10,len(numeric)),num_samples=500)
    result={"observation_date":observation_date,"category":category,"model":name,"local_surrogate_r2":float(exp.score),"contributions":[{"rule":name,"contribution":float(value)} for name,value in exp.as_list()],"stability_seeds":[42],"text":"Approximation locale LIME sur variables numériques; à interpréter avec sa fidélité et sa stabilité limitée."}
    out=root/"reports/lime_local.json";out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result
