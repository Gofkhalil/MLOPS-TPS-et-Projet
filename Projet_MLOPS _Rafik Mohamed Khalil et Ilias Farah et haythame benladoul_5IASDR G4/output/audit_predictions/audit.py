"""Exécuter depuis la racine du dépôt avec Python 3.12 et le service FastAPI actif."""
import hashlib, json, sys
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
import requests
import joblib
from dotenv import dotenv_values
from sklearn import metrics as m
from sklearn.metrics import auc, precision_recall_curve
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

root = Path.cwd()
sys.path.insert(0,str(root))
out = Path(__file__).parent
def read(p): return json.loads(Path(p).read_text(encoding="utf8"))
def dump(name,data):
    (out/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str,allow_nan=False),encoding="utf8")
s=requests.Session()
s.headers["X-API-Key"]=dotenv_values(".env")["FUNDFLOW_API_KEY"]
def api(method,payload):
    response=s.post("http://127.0.0.1:8000/api/v1/lab/"+method,json=payload,timeout=125)
    response.raise_for_status()
    return response.json()
def predict(cat,date,**extra): return api("predict",dict(category=cat,date=date,**extra))
src=Path("data/processed/opcvm_weekly.parquet")
raw=pd.read_parquet(src)
raw.date=pd.to_datetime(raw.date)
srcrows=raw.set_index(["category","date"],verify_integrity=True)
train,val,test=[pd.read_parquet(f"data/splits/{k}.parquet").dropna(subset=["label_net_flow_ratio_pct"]) for k in ("train","validation","test")]
assert train.target_date.max()<val.date.min() and val.target_date.max()<test.date.min()
assert len(test)==204 and not test.duplicated(["category","date"]).any()
meta=read("models/experiments/validation_metrics.json")
q=next(r["category_thresholds_train_only"] for r in meta["results"] if r["task"]=="exceptional_outflow")
assert all(np.isclose(v,train.groupby("category").label_net_flow_ratio_pct.quantile(.1)[k]) for k,v in q.items())
paths=[Path(p) for p in ["models/automl/flaml_budget_15s.joblib","models/experiments/logistic.joblib","models/experiments/random_forest_risk.joblib"]]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
version=hashlib.sha256(b"".join(p.read_bytes() for p in paths)).hexdigest()[:16]
bundle,lr,rf=[joblib.load(p) for p in paths]
est=bundle["automl"].model.estimator
features=bundle["features"]
assert list(lr.feature_names_in_)==features==list(rf.feature_names_in_)
def safeparams(model): return {k:(None if isinstance(v,float) and not np.isfinite(v) else v) for k,v in model.get_params(deep=False).items()}
audit={"version":version,"sha256":{str(p):sha(p) for p in paths+[src]},"features":features,"q10":q,
"params":{"XGBoost":safeparams(est),"logistic":safeparams(lr.steps[-1][1]),"forest":safeparams(rf.steps[-1][1])},
"preprocessors":[str(x) for x in [bundle["preprocessor"],lr.steps[0][1],rf.steps[0][1]]],
"splits":{k:[len(df),str(df.date.min()),str(df.target_date.max())] for k,df in zip(("train","validation","test"),(train,val,test))}}
dump("artefacts.json",audit)
records=[]
for t in test.itertuples():
    a=srcrows.loc[(t.category,t.date)]
    target=t.date+pd.Timedelta(days=7)
    b=srcrows.loc[(t.category,target)]
    y=b.subscriptions_mad-b.redemptions_mad
    ratio=100*y/a.net_assets_mad
    day=t.date.date().isoformat()
    r=predict(t.category,day)
    assert r["model_version"]==version and r["target_date"]==target.date().isoformat() and r["source_sha256"]==a.source_sha256
    assert target==t.target_date and np.isclose(ratio,t.label_net_flow_ratio_pct)
    x=r["predicted_net_flow_ratio_pct"]; mad=r["predicted_net_flow_mad"]
    dl=r["outflow_score_uncalibrated"]; rs=r["exceptional_outflow_score_uncalibrated"]
    real=int(y<0); direction=int(dl>=.5); risk=int(rs>=.5); yr=int(ratio<=q[t.category])
    assert yr==t.label_exceptional_outflow and real==t.label_outflow and np.isclose(x*a.net_assets_mad/100,mad)
    agree=(int(x<0)==direction); coherent=agree and (not risk or direction==1)
    records.append(dict(category=t.category,date=day,target=r["target_date"],assets=a.net_assets_mad,S=a.subscriptions_mad,R=a.redemptions_mad,S7=b.subscriptions_mad,R7=b.redemptions_mad,actual_mad=y,pred_mad=mad,actual=ratio,pred=x,error=abs(x-ratio),error_mad=abs(mad-y),sign=int(np.sign(x)),direction_score=dl,direction=direction,ui_direction=r["direction"],actual_direction=real,risk_score=rs,risk=risk,actual_risk=yr,q10=q[t.category],hybrid=r["decision"],sign_ok=int(np.sign(x)==np.sign(y)),direction_ok=int(real==direction),risk_ok=int(yr==risk),agree=agree,coherent=coherent,latency_ms=r["latency_ms"],version=version,persistence=100*(a.subscriptions_mad-a.redemptions_mad)/a.net_assets_mad))
d=pd.DataFrame(records)
def csv(name,df): df.to_csv(out/(name+".csv"),index=False,encoding="utf-8-sig")
csv("observations",d)
# Rejouer indépendamment les artefacts sur les mêmes lignes et compter les feuilles effectivement atteintes.
xx=test[features]
transformed=bundle["preprocessor"].transform(xx)
leaves=est.apply(transformed)
for actual,expected in [(est.predict(transformed),d.pred),(lr.predict_proba(xx)[:,1],d.direction_score),(rf.predict_proba(xx)[:,1],d.risk_score)]:
    np.testing.assert_allclose(actual,expected,rtol=1e-6,atol=1e-6)
audit.update(leaf_patterns=len(np.unique(leaves,axis=0)),distinct_predictions=d.pred.nunique(),distribution=d.pred.value_counts().head(10).to_dict(),train_mae=float(m.mean_absolute_error(train.label_net_flow_ratio_pct,est.predict(bundle["preprocessor"].transform(train[features])))),train_r2=float(m.r2_score(train.label_net_flow_ratio_pct,est.predict(bundle["preprocessor"].transform(train[features])))))
dump("artefacts.json",audit)
reg=[];cls=[];groups=[]
for name,g in [("Global",d),*d.groupby("category")]:
    groups.append(dict(category=name,n=len(g),outflows=g.actual_direction.sum(),events=g.actual_risk.sum(),contradictions=(~g.agree).sum(),contradiction_rate=(~g.agree).mean(),coherence=g.coherent.mean(),all_correct=(g.sign_ok*g.direction_ok*g.risk_ok).mean()))
    for model,pred in [("XGBoost",g.pred),("persistance",g.persistence)]:
        h=g.loc[pred.notna()];p=pred.dropna();diff=p-h.actual;md=diff*h.assets/100
        reg.append(dict(category=name,model=model,n=len(p),mae=diff.abs().mean(),rmse=np.mean(diff**2)**.5,r2=m.r2_score(h.actual,p),median_abs=diff.abs().median(),mae_mad=md.abs().mean(),bias_mad=md.mean(),bias=diff.mean(),sign_accuracy=np.mean(np.sign(h.actual)==np.sign(p)),positive=(p>0).mean(),negative=(p<0).mean(),observed_positive=(h.actual>0).mean(),distinct=p.nunique()))
    for task,y,score,train_y in [("direction",g.actual_direction,g.direction_score,train.label_outflow),("risque",g.actual_risk,g.risk_score,train.label_exceptional_outflow)]:
        for model,p in [("modèle",score),("prévalence train",np.repeat(train_y.mean(),len(y))),("toujours positif",np.ones(len(y)))]:
            z=np.asarray(p)>=.5
            tn,fp,fn,tp=m.confusion_matrix(y,z,labels=[0,1]).ravel()
            both=y.nunique()==2
            precision,recall,_=precision_recall_curve(y,p) if both else ([],[],[])
            cls.append(dict(category=name,task=task,model=model,n=len(y),positive=int(y.sum()),tn=tn,fp=fp,fn=fn,tp=tp,accuracy=m.accuracy_score(y,z),precision=m.precision_score(y,z,zero_division=0),recall=m.recall_score(y,z,zero_division=0),f1=m.f1_score(y,z,zero_division=0),balanced=m.balanced_accuracy_score(y,z) if both else None,roc_auc=m.roc_auc_score(y,p) if both else None,pr_auc=auc(recall,precision) if both else None,average_precision=m.average_precision_score(y,p) if both else None,brier=m.brier_score_loss(y,p)))
for k,rows in [("regression",reg),("classifications",cls),("coherence",groups)]: csv(k,pd.DataFrame(rows))
def ranked(df):
    return df.assign(all_ok=(df.sign_ok*df.direction_ok*df.risk_ok*df.coherent).astype(int)).sort_values(["all_ok","sign_ok","direction_ok","risk_ok","coherent","error","date"],ascending=[False]*5+[True,True])
best=ranked(d)
csv("top20",best.head(20));csv("meilleur_par_categorie",best.groupby("category",sort=False).head(1))
csv("pires5",d.nlargest(5,"error"));csv("contradictions",d[~d.agree])
examples={k:(v.iloc[0].to_dict() if len(v) else None) for k,v in {"global":best,"trois":best[best.all_ok==1],"sortie":best[(best.actual_direction==1)&(best.direction_ok==1)],"entrée":best[(best.actual>0)&(best.direction_ok==1)],"exceptionnelle":best[(best.actual_risk==1)&(best.risk_ok==1)],"régression":d.nsmallest(1,"error")}.items()}
dump("selections.json",examples)
cases=[]
for c,dt in [("Actions","2026-10-23"),("Contractuel","2026-09-18"),("Monétaire","2026-10-16"),("Actions","2026-11-20")]:
    hit=d[(d.category==c)&(d.date==dt)]
    cases.append(hit.iloc[0].to_dict() if len(hit) else dict(category=c,date=dt,scope="hors test figé",**{k:v for k,v in predict(c,dt).items() if k!="category"}))
dump("cas_signales.json",cases)
sim=predict("Monétaire","2026-11-20",mode="whatif",overrides={"redemptions_mad":24509096953})
back=api("backtest",dict(category="Actions",start="2026-01-01",end="2026-11-20",model="regression"))
dump("simulation_backtest.json",dict(whatif=sim,backtest=back))
print(best.head(5)[["category","date","actual","pred","error","error_mad"]].to_string(index=False))

