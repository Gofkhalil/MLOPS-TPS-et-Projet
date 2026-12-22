"""Export target-labelled Orange .tab files from the verified AMMC splits."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "orange" / "data"
SOURCES = [
    ("history", "data/processed/opcvm_weekly.csv", None),
    ("train_regression", "data/splits/train.csv", "label_net_flow_ratio_pct"),
    ("validation_regression", "data/splits/validation.csv", "label_net_flow_ratio_pct"),
    ("train_direction", "data/splits/train.csv", "label_outflow"),
    ("validation_direction", "data/splits/validation.csv", "label_outflow"),
    ("train_risk", "data/splits/train.csv", "label_exceptional_outflow"),
    ("validation_risk", "data/splits/validation.csv", "label_exceptional_outflow"),
]
EXCLUDED = {
    "date", "category", "source_file", "source_url", "source_sha256", "source_sheet",
    "retrieved_at", "last_modified", "target_date", "future_net_flow_mad",
    "net_flow_mad", "subscriptions_mad", "redemptions_mad",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export(name: str, source: str, target: str | None) -> dict:
    source_path = ROOT / source
    frame = pd.read_csv(source_path)
    if target:
        frame = frame.dropna(subset=[target]).copy()
    features = [
        column for column in frame.columns
        if column not in EXCLUDED and not column.startswith("source_")
        and not column.startswith("label_")
    ]
    columns = ["date", "category", *features]
    if target:
        columns.append(target)
    types = ["s", "d", *("d" if col in {"label_outflow", "label_exceptional_outflow"} else "c" for col in columns[2:])]
    roles = ["meta", "meta", *("class" if col == target else "" for col in columns[2:])]
    destination = OUT / f"{name}.tab"
    with destination.open("w", encoding="utf-8", newline="") as stream:
        stream.write("\t".join(columns) + "\n")
        stream.write("\t".join(types) + "\n")
        stream.write("\t".join(roles) + "\n")
        for row in frame[columns].itertuples(index=False, name=None):
            values = []
            for value in row:
                if pd.isna(value):
                    values.append("")
                elif isinstance(value, (int, float)) and not isinstance(value, bool):
                    values.append(format(value, ".15g"))
                else:
                    values.append(str(value).replace("\t", " ").replace("\n", " "))
            stream.write("\t".join(values) + "\n")
    return {
        "file": destination.relative_to(ROOT).as_posix(), "rows": len(frame),
        "columns": columns, "class_target": target,
        "source": source, "source_sha256": digest(source_path),
        "sha256": digest(destination),
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {"source": "AMMC publications on data.gov.ma", "files": [export(*item) for item in SOURCES]}
    path = OUT / "manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Orange inputs: {len(manifest['files'])} files; provenance: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
