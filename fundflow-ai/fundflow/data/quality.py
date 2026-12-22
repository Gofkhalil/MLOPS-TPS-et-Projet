from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REQUIRED = {"date", "category", "net_assets_mad"}
ALLOWED_CATEGORIES = {"Actions", "Diversifiés", "Monétaire", "Obligations court terme", "Obligations moyen et long terme", "Contractuel"}


def validate_frame(frame: pd.DataFrame, *, min_rows: int = 1) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    missing = sorted(REQUIRED - set(frame.columns))
    if missing:
        errors.append(f"Colonnes requises absentes: {missing}")
    if len(frame) < min_rows:
        errors.append(f"Nombre de lignes inférieur à {min_rows}")
    if not missing:
        dates = pd.to_datetime(frame["date"], errors="coerce")
        if dates.isna().any(): errors.append(f"{int(dates.isna().sum())} dates invalides/manquantes")
        cats = frame["category"].astype("string").str.strip()
        unknown = sorted(set(cats.dropna()) - ALLOWED_CATEGORIES)
        if unknown: warnings.append(f"Catégories à mapper/valider: {unknown}")
        if cats.isna().any(): errors.append("Catégories manquantes")
        if frame.duplicated(["date", "category"]).any(): errors.append("Doublons date-catégorie")
        assets = pd.to_numeric(frame["net_assets_mad"], errors="coerce")
        if assets.isna().any(): warnings.append(f"Actifs nets manquants/non numériques: {int(assets.isna().sum())}")
        if (assets.dropna() <= 0).any(): errors.append("Actifs nets non strictement positifs")
        numeric = frame.select_dtypes(include=[np.number])
        if np.isinf(numeric.to_numpy()).any(): errors.append("Valeurs infinies détectées")
        for column in ("subscriptions_mad", "redemptions_mad"):
            if column in frame and (pd.to_numeric(frame[column], errors="coerce") < 0).any(): warnings.append(f"Valeurs négatives à vérifier: {column}")
        if "market_share_pct" in frame:
            totals = frame.assign(_date=dates, _share=pd.to_numeric(frame.market_share_pct, errors="coerce")).groupby("_date")._share.sum(min_count=1).dropna()
            if len(totals) and ((totals < 90) | (totals > 110)).any(): warnings.append("Parts de marché agrégées hors plage indicative 90–110 %")
    return {"valid": not errors, "row_count": int(len(frame)), "columns": list(map(str, frame.columns)), "errors": errors, "warnings": warnings}


def write_report(report: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


def require_valid(frame: pd.DataFrame, **kwargs) -> None:
    result = validate_frame(frame, **kwargs)
    if not result["valid"]:
        raise ValueError("; ".join(result["errors"]))
