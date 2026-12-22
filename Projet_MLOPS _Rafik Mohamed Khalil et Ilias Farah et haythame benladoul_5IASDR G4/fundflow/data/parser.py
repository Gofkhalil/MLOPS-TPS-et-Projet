from __future__ import annotations

import hashlib
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

CATEGORY_MAP = {
    "actions": "Actions", "diversifies": "Diversifiés", "diversifie": "Diversifiés",
    "monetaire": "Monétaire", "obligations ct": "Obligations court terme",
    "obligations court terme": "Obligations court terme", "obligations mlt": "Obligations moyen et long terme",
    "obligations moyen et long terme": "Obligations moyen et long terme", "contractuel": "Contractuel",
}


def _fold(value: Any) -> str:
    value = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", value.replace("\xa0", " ")).strip()


def canonical_category(value: Any) -> str | None:
    return CATEGORY_MAP.get(_fold(value))


def date_from_name(name: str, source_year: int | None = None) -> pd.Timestamp | None:
    stem = Path(name).stem
    for pattern, fmt in ((r"(?<!\d)(\d{2})[-.\s]+(\d{2})[-.\s]+(20\d{2})(?!\d)", "%d-%m-%Y"),
                         (r"(?<!\d)(\d{2})[._\s-]?(\d{2})[._\s-]?(20\d{2})(?!\d)", "%d%m%Y")):
        m = re.search(pattern, stem)
        if m:
            raw = "-".join(m.groups()) if fmt == "%d-%m-%Y" else "".join(m.groups())
            try: return pd.Timestamp(datetime.strptime(raw, fmt))
            except ValueError: pass
    if source_year:
        m = re.search(r"(?<!\d)(\d{2})(\d{2})(\d{2})(?!\d)", stem)
        if m:
            day, month, short_year = map(int, m.groups())
            year = 2000 + short_year
            if year == source_year:
                try: return pd.Timestamp(year=year, month=month, day=day)
                except ValueError: pass
    return None


def _find_header(rows: list[list[Any]], must_contain: tuple[str, ...]) -> tuple[int, list[str]] | None:
    for index, row in enumerate(rows):
        cells = [_fold(x) for x in row]
        joined = " | ".join(cells)
        if all(token in joined for token in must_contain): return index, cells
    return None


def _to_number(value: Any) -> float | None:
    if value is None or pd.isna(value): return None
    if isinstance(value, (int, float)): return float(value)
    text = str(value).replace("\u202f", "").replace("\xa0", "").replace(" ", "").replace("%", "").replace(",", ".")
    try: return float(text)
    except ValueError: return None


def parse_workbook(path: Path, metadata: dict[str, Any] | None = None) -> pd.DataFrame:
    """Parse les blocs réellement observés dans les classeurs AMMC (actif, performance, flux)."""
    path = Path(path)
    metadata = metadata or {}
    date = date_from_name(metadata.get("name", path.name), metadata.get("year"))
    if date is None: raise ValueError(f"Date de publication introuvable dans le nom: {path.name}")
    try: sheets = pd.read_excel(path, sheet_name=None, header=None, dtype=object)
    except ImportError as exc: raise RuntimeError(f"Moteur Excel manquant pour {path.suffix}: {exc}") from exc
    if not sheets: raise ValueError("Aucune feuille lisible")
    primary: dict[str, dict[str, Any]] = {}
    index_data: dict[str, dict[str, Any]] = {}
    flow_data: dict[str, dict[str, float | None]] = {}
    detected = False
    for sheet_name, frame in sheets.items():
        rows = frame.where(pd.notna(frame), None).values.tolist()
        # Block A: category, count, net assets, share, changes.
        h = _find_header(rows, ("categorie", "nombre opcvm"))
        if h:
            detected = True; header_i, header = h
            category_col = header.index("categorie")
            columns = {"nombre opcvm": "fund_count", "montant": "net_assets_mad", "structure": "market_share_pct",
                       "variation hebdomadaire": "asset_weekly_pct", "variation mensuelle": "asset_monthly_pct", "variation annuelle": "asset_annual_pct"}
            for row in rows[header_i + 1:]:
                if not row or category_col >= len(row) or _fold(row[category_col]) in {"total", ""}: break
                cat = canonical_category(row[category_col])
                if not cat: continue
                record = primary.setdefault(cat, {})
                for position, label in enumerate(header):
                    target = next((dest for key, dest in columns.items() if key == label), None)
                    if target and position < len(row): record[target] = _to_number(row[position])
        # Block B: performance index by category.
        h = _find_header(rows, ("categorie", "indices"))
        if h:
            detected = True; header_i, header = h
            category_col = header.index("categorie")
            index_col = header.index("indices")
            variation_cols = [i for i, name in enumerate(header) if name.startswith("variation")]
            for row in rows[header_i + 1:]:
                if not row or category_col >= len(row) or not _fold(row[category_col]): break
                raw_cat = re.sub(r"\d+$", "", str(row[category_col])).strip()
                cat = canonical_category(raw_cat)
                if not cat: continue
                index_data[cat] = {"performance_index": _to_number(row[index_col]) if index_col < len(row) else None}
                for suffix, position in zip(("weekly", "monthly", "annual"), variation_cols):
                    if position < len(row): index_data[cat][f"performance_{suffix}_pct"] = _to_number(row[position])
        # Block C: pivoted subscriptions / redemptions. Some releases use an alternate layout.
        h = _find_header(rows, ("categorie", "actions", "contractuel"))
        if h:
            detected = True; header_i, header = h
            label_col = header.index("categorie")
            cats = [canonical_category(x) for x in rows[header_i][label_col + 1:]]
            for row in rows[header_i + 1:header_i + 5]:
                if not row or label_col >= len(row): continue
                label = _fold(row[label_col])
                field = "subscriptions_mad" if "souscription" in label else "redemptions_mad" if "rachat" in label else None
                if not field: continue
                for cat, value in zip(cats, row[label_col + 1:]):
                    if cat: flow_data.setdefault(cat, {})[field] = _to_number(value)
    if not detected: raise ValueError(f"Structure OPCVM non reconnue: {path.name}; feuilles={list(sheets)}")
    sha = metadata.get("sha256")
    if not sha:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""): digest.update(chunk)
        sha = digest.hexdigest()
    records=[]
    for category, fields in primary.items():
        records.append({"date": date, "category": category, **fields, **index_data.get(category, {}), **flow_data.get(category, {}),
                        "source_year": int(metadata.get("year", date.year)), "source_file": metadata.get("name", path.name),
                        "source_url": metadata.get("url"), "source_sha256": sha, "source_sheet": ";".join(sheets),
                        "retrieved_at": metadata.get("retrieved_at"), "last_modified": metadata.get("last_modified")})
    if not records: raise ValueError(f"Tables reconnues mais aucune catégorie harmonisée: {path.name}")
    return pd.DataFrame(records)
