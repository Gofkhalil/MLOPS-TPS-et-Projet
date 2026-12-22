from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


def population_stability_index(reference: pd.Series, current: pd.Series, bins: int = 10) -> float | None:
    ref=pd.to_numeric(reference,errors="coerce").dropna().to_numpy();cur=pd.to_numeric(current,errors="coerce").dropna().to_numpy()
    if len(ref)<20 or len(cur)<10:return None
    edges=np.unique(np.quantile(ref,np.linspace(0,1,bins+1)))
    if len(edges)<3:return 0.0
    edges[0]-=1e-12;edges[-1]+=1e-12
    rp=np.histogram(ref,bins=edges)[0]/len(ref);cp=np.histogram(cur,bins=edges)[0]/len(cur)
    rp=np.clip(rp,1e-6,None);cp=np.clip(cp,1e-6,None)
    return float(np.sum((cp-rp)*np.log(cp/rp)))


def run_monitoring(root: Path, threshold: float = .2) -> dict:
    root=Path(root);train=pd.read_parquet(root/"data/splits/train.parquet");current=pd.read_parquet(root/"data/processed/opcvm_weekly.parquet")
    latest=pd.Timestamp(current.date.max())
    recent=current[pd.to_datetime(current.date)>=latest-pd.Timedelta(days=365)]
    columns=[c for c in train.select_dtypes(include="number") if c in recent]
    rows=[]
    for col in columns:
        psi=population_stability_index(train[col],recent[col])
        rows.append({"feature":col,"psi":psi,"status":"insufficient_data" if psi is None else "review" if psi>=threshold else "stable","reference_n":int(train[col].notna().sum()),"current_n":int(recent[col].notna().sum())})
    frame=pd.DataFrame({"feature":[x["feature"] for x in rows],"psi":[x["psi"] for x in rows]})
    result={"created_at":pd.Timestamp.now(tz="UTC").isoformat(),"source":"local train split vs last 365 days of AMMC publications","method":"PSI on reference decile bins","threshold":threshold,"rows":rows,"categorical_category_counts":recent.category.value_counts().to_dict(),"note":"Un signal PSI indique une analyse, jamais une promotion automatique; samples et catégories hétérogènes limitent l'interprétation."}
    out=root/"reports/monitoring.json";out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path.cwd());a=p.parse_args();print(json.dumps(run_monitoring(a.root),ensure_ascii=False,indent=2))
