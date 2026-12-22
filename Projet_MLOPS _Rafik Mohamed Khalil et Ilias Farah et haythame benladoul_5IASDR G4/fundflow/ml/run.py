from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

from fundflow.data.features import build_exact_horizon_labels, build_features
from fundflow.ml.train import temporal_masks, train_baselines


def run(root: Path) -> dict:
    root=Path(root)
    source=root/"data/processed/opcvm_weekly.parquet"
    if not source.exists(): raise FileNotFoundError("Exécutez fundflow.data.prepare avant l'entraînement")
    params=yaml.safe_load((root/"params.yaml").read_text(encoding="utf-8"))
    raw=pd.read_parquet(source)
    engineered=build_features(raw)
    labelled=build_exact_horizon_labels(engineered,int(params["data"]["horizon_days"]))
    split_dir=root/"data/splits";split_dir.mkdir(parents=True,exist_ok=True)
    masks=temporal_masks(labelled,params)
    train_mask=masks["train"] & labelled.label_net_flow_ratio_pct.notna()
    q=float(params.get("model",{}).get("risk_quantile",0.10))
    thresholds=labelled.loc[train_mask].groupby("category").label_net_flow_ratio_pct.quantile(q).to_dict()
    labelled["label_exceptional_outflow"]=[int(pd.notna(y) and c in thresholds and y <= thresholds[c]) for c,y in zip(labelled.category,labelled.label_net_flow_ratio_pct)]
    for name,mask in masks.items():
        selected=labelled.loc[mask].copy()
        selected.to_parquet(split_dir/f"{name}.parquet",index=False)
        selected.to_csv(split_dir/f"{name}.csv",index=False)
    (root/"data/interim/features.parquet").parent.mkdir(parents=True,exist_ok=True)
    labelled.to_parquet(root/"data/interim/features.parquet",index=False)
    return train_baselines(labelled,params,root/"models/experiments")


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path.cwd());a=p.parse_args()
    print(json.dumps(run(a.root),ensure_ascii=False,indent=2))
