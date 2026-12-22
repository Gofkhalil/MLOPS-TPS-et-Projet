from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd

from fundflow.data.parser import parse_workbook
from fundflow.data.quality import validate_frame, write_report


def prepare(root: Path) -> dict:
    root = Path(root)
    manifest_path = root / "data/reference/download_manifest.json"
    if not manifest_path.exists(): raise FileNotFoundError("Lancez d'abord la collecte AMMC")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    quarantine = root / "data/quarantine"; quarantine.mkdir(parents=True, exist_ok=True)
    parsed, errors = [], []
    for item in manifest.get("resources", []):
        if item.get("status") not in {"downloaded", "unchanged"} or not item.get("path"): continue
        path = root / item["path"]
        try:
            parsed.append(parse_workbook(path, item))
        except Exception as exc:
            errors.append({"path": item["path"], "resource_id": item.get("resource_id"), "name": item.get("name"), "error": f"{type(exc).__name__}: {exc}"})
    (quarantine / "parse_errors.json").write_text(json.dumps(errors, ensure_ascii=False, indent=2), encoding="utf-8")
    if not parsed: raise ValueError("Aucun classeur reconnu; erreurs dans data/quarantine/parse_errors.json")
    full = pd.concat(parsed, ignore_index=True, sort=False)
    # Keep all source versions in interim; choose a documented latest-source winner for the canonical table.
    full["_modified_order"] = full.get("last_modified", pd.Series(index=full.index, dtype="string")).fillna("").astype(str)
    full["_retrieved_order"] = full.get("retrieved_at", pd.Series(index=full.index, dtype="string")).fillna("").astype(str)
    all_path = root / "data/interim/publications_all_versions.parquet"; all_path.parent.mkdir(parents=True, exist_ok=True)
    full.drop(columns=["_modified_order", "_retrieved_order"]).to_parquet(all_path, index=False)
    full = full.sort_values(["_modified_order", "_retrieved_order", "source_sha256"], kind="stable")
    duplicate_count = int(full.duplicated(["date", "category"], keep="last").sum())
    canonical = full.drop_duplicates(["date", "category"], keep="last").drop(columns=["_modified_order", "_retrieved_order"])
    canonical = canonical.sort_values(["date", "category"]).reset_index(drop=True)
    report = validate_frame(canonical)
    report.update({"source_resources_parsed": len(parsed), "source_rows_before_dedup": len(full), "canonical_rows": len(canonical), "duplicate_rows_resolved": duplicate_count, "parse_errors": len(errors), "date_min": str(canonical.date.min()), "date_max": str(canonical.date.max()), "categories": sorted(canonical.category.dropna().unique().tolist()), "missing_by_column": {str(k): int(v) for k, v in canonical.isna().sum().items()}})
    write_report(report, root / "data/reference/data_quality_report.json")
    out = root / "data/processed/opcvm_weekly.parquet"; out.parent.mkdir(parents=True, exist_ok=True)
    canonical.to_parquet(out, index=False)
    canonical.to_csv(out.with_suffix(".csv"), index=False, encoding="utf-8")
    # Human-readable inventory sourced from the official package/resource metadata.
    inventory = [{k: item.get(k) for k in ("year", "resource_id", "name", "format", "url", "size_bytes", "sha256", "status", "last_modified", "path")} for item in manifest.get("resources", [])]
    (root / "data/reference/publication_inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument("--root",type=Path,default=Path.cwd());args=parser.parse_args()
    print(json.dumps(prepare(args.root),ensure_ascii=False,indent=2))
