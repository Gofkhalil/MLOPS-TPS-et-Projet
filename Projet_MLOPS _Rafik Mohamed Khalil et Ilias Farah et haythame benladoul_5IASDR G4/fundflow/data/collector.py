from __future__ import annotations

import hashlib
import json
import logging
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests

LOG = logging.getLogger(__name__)
API = "https://data.gov.ma/data/api/3/action"
YEARS = range(2016, datetime.now().year + 1)


def discover(session: requests.Session | None = None, years=YEARS, *, strict: bool = False) -> list[dict[str, Any]]:
    """Découvre uniquement les ressources OPCVM Excel des paquets annuels CKAN."""
    client = session or requests.Session()
    found: list[dict[str, Any]] = []
    for year in years:
        package_id = f"stat-hebdo-opcvm-{year}"
        try:
            response = client.get(f"{API}/package_show", params={"id": package_id}, timeout=30)
            response.raise_for_status()
            payload = response.json()
            if not payload.get("success"):
                if strict:
                    raise ValueError(f"Paquet CKAN indisponible: {package_id}")
                LOG.warning("CKAN n'a pas trouvé %s", package_id)
                continue
            package = payload["result"]
            for resource in package.get("resources", []):
                fmt = str(resource.get("format", "")).lower().strip().lstrip(".")
                name = str(resource.get("name", ""))
                if fmt not in {"xls", "xlsx"} and Path(urlparse(str(resource.get("url", ""))).path).suffix.lower() not in {".xls", ".xlsx"}:
                    continue
                if not resource.get("url"):
                    continue
                found.append({"year": year, "package_id": package_id, "package_title": package.get("title"),
                              "package_url": f"https://www.data.gov.ma/data/fr/dataset/{package_id}",
                              "resource_id": resource.get("id"), "name": name,
                              "format": fmt or Path(name).suffix.lstrip(".").lower(),
                              "url": resource["url"], "last_modified": resource.get("last_modified"),
                              "metadata_modified": package.get("metadata_modified"),
                              "license_id": package.get("license_id"), "license_title": package.get("license_title")})
        except (requests.RequestException, ValueError, KeyError) as exc:
            if strict:
                raise
            LOG.exception("Échec discovery %s: %s", package_id, exc)
    return found


def _safe_filename(name: str) -> str:
    name = re.sub(r"[^\w.() -]+", "_", name, flags=re.UNICODE).strip(" .")
    return name or "publication.xlsx"


def collect(root: Path, session: requests.Session | None = None, years=YEARS, delay_s: float = 0.05, *, catalog=None) -> dict[str, Any]:
    """Télécharge de façon reprenable et immuable; les corrections obtiennent un nouveau hash."""
    root = Path(root)
    raw = root / "data" / "raw"
    reference = root / "data" / "reference"
    raw.mkdir(parents=True, exist_ok=True)
    reference.mkdir(parents=True, exist_ok=True)
    client = session or requests.Session()
    if catalog is None:
        catalog = discover(client, years)
    manifest_path = reference / "download_manifest.json"
    previous = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"resources": []}
    prior_by_id = {str(x.get("resource_id")): x for x in previous.get("resources", [])}
    report: dict[str, Any] = {"retrieved_at": datetime.now(timezone.utc).isoformat(), "discovered": len(catalog), "downloaded": 0, "unchanged": 0, "errors": [], "resources": []}
    for resource in catalog:
        old = prior_by_id.get(str(resource.get("resource_id")), {})
        try:
            cached_path = root / old["path"] if old.get("path") else None
            if (old.get("last_modified") and old.get("last_modified") == resource.get("last_modified")
                    and old.get("url") == resource.get("url")
                    and cached_path is not None and cached_path.exists()):
                report["resources"].append({**old, **resource, "status": "unchanged"})
                report["unchanged"] += 1
                continue
            response = client.get(resource["url"], timeout=(15, 90), stream=True)
            response.raise_for_status()
            chunks = []
            digest = hashlib.sha256()
            for chunk in response.iter_content(1024 * 128):
                if chunk:
                    chunks.append(chunk)
                    digest.update(chunk)
            body = b"".join(chunks)
            sha = digest.hexdigest()
            if old.get("sha256") == sha and old.get("path") and (root / old["path"]).exists():
                record = {**old, **resource, "status": "unchanged"}
                report["unchanged"] += 1
            else:
                filename = f"{resource['year']}_{resource['resource_id']}_{sha[:12]}_{_safe_filename(resource['name'])}"
                dest = raw / filename
                if not dest.exists():
                    dest.write_bytes(body)
                record = {**resource, "sha256": sha, "size_bytes": len(body), "path": dest.relative_to(root).as_posix(), "retrieved_at": report["retrieved_at"], "status": "downloaded"}
                report["downloaded"] += 1
            report["resources"].append(record)
        except requests.RequestException as exc:
            error = {"resource_id": resource.get("resource_id"), "name": resource.get("name"), "url": resource.get("url"), "error": str(exc), "at": report["retrieved_at"]}
            report["errors"].append(error)
            report["resources"].append({**resource, **old, "status": "error", "error": str(exc)})
            LOG.error("Téléchargement impossible (%s): %s", resource.get("name"), exc)
        if delay_s:
            time.sleep(delay_s)
    # Preserve historical entries not rediscovered, including prior bytes and failures.
    current_ids = {str(x.get("resource_id")) for x in report["resources"]}
    report["resources"] = [x for x in previous.get("resources", []) if str(x.get("resource_id")) not in current_ids] + report["resources"]
    manifest_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (reference / "collection_report.json").write_text(json.dumps({k: v for k, v in report.items() if k != "resources"}, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    import argparse
    import yaml
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--start-year", type=int)
    parser.add_argument("--end-year", type=int)
    args = parser.parse_args()
    params_path=args.root/"params.yaml"
    config=yaml.safe_load(params_path.read_text(encoding="utf-8")) if params_path.exists() else {}
    start_year=args.start_year or int(config.get("data",{}).get("start_year",2016))
    end_year=args.end_year or int(config.get("data",{}).get("end_year",datetime.now().year))
    logging.basicConfig(level=logging.INFO)
    result = collect(args.root, years=range(start_year, end_year + 1))
    print(json.dumps({k: v for k, v in result.items() if k != "resources"}, ensure_ascii=False, indent=2))
