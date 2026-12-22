"""Check the AMMC catalogue and prepare changed publications in isolation."""

import argparse
import hashlib
import json
import shutil
from datetime import date
from pathlib import Path

from prefect import flow, task
from prefect.cache_policies import NO_CACHE
from filelock import FileLock

from fundflow.data.collector import collect, discover
from fundflow.data.prepare import prepare
from fundflow.ml.publication_candidates import compare_and_refit, read_json, save_json, track_comparison


def fingerprint(resources):
    entries = sorted((str(item["resource_id"]), item["sha256"]) for item in resources if item.get("sha256"))
    return hashlib.sha256(json.dumps(entries).encode()).hexdigest()


@task(retries=2, retry_delay_seconds=30, cache_policy=NO_CACHE)
def check_publications(root: str):
    project = Path(root).resolve()
    workspace = project / "data" / "publication_watch"
    baseline = project / "data/reference/download_manifest.json"
    initial = json.loads(baseline.read_text(encoding="utf-8"))["resources"]
    year = date.today().year
    catalog = discover(years=(year - 1, year), strict=True)
    if not catalog:
        raise RuntimeError("Catalogue AMMC Excel vide.")
    manifest = workspace / "data/reference/download_manifest.json"
    checkpoint = workspace / "prepared.sha256"
    if not manifest.exists():
        for item in initial:
            if item.get("status") in {"downloaded", "unchanged"} and item.get("path"):
                source = project / item["path"]
                target = workspace / item["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        manifest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(baseline, manifest)

    report = collect(workspace, catalog=catalog)
    if report["errors"]:
        raise RuntimeError(f"{len(report['errors'])} téléchargement(s) AMMC en échec.")
    current = fingerprint(report["resources"])
    previous = checkpoint.read_text().strip() if checkpoint.exists() else fingerprint(initial)
    if current == previous:
        return {"status": "unchanged", "catalogue": len(catalog)}
    quality = prepare(workspace)
    if not quality["valid"] or quality["parse_errors"]:
        raise RuntimeError("Préparation AMMC refusée. Consulter les rapports dans publication_watch.")
    temporary = checkpoint.with_suffix(".tmp")
    temporary.write_text(current, encoding="ascii")
    temporary.replace(checkpoint)
    return {"status": "prepared", "rows": quality["canonical_rows"], "latest": quality["date_max"]}


@task(name="Comparer puis réentraîner les trois modèles", cache_policy=NO_CACHE)
def train_candidates(project: Path, workspace: Path, digest: str, output: Path):
    manifest = workspace / "data/reference/download_manifest.json"
    if fingerprint(read_json(manifest)["resources"]) != digest:
        raise RuntimeError("Empreinte du lot préparé incohérente.")
    output.mkdir(parents=True, exist_ok=True)
    shutil.copy2(manifest, output / "manifest.json")
    return compare_and_refit(project, workspace, digest, output)


@task(name="Archiver la comparaison dans MLflow", retries=2, retry_delay_seconds=5, cache_policy=NO_CACHE)
def archive_candidates(project: Path, output: Path, report):
    return track_comparison(project, output, report)


@flow(name="FundFlow - veille AMMC", log_prints=True)
def publication_watch(root: str):
    project = Path(root).resolve()
    workspace = project / "data/publication_watch"
    workspace.mkdir(parents=True, exist_ok=True)
    with FileLock(str(workspace / "pipeline.lock"), timeout=600):
        result = check_publications(root)
        prepared = workspace / "prepared.sha256"
        if not prepared.exists():
            return result
        digest = prepared.read_text(encoding="ascii").strip()
        output = workspace / "candidates" / digest
        receipt = output / "completed.json"
        if receipt.exists():
            completed = read_json(receipt)
            status = "already_processed"
        else:
            report = train_candidates(project, workspace, digest, output)
            run_id = archive_candidates(project, output, report) if report["decision"] != "waiting_for_labels" else None
            completed = {"fingerprint": digest, "decision": report["decision"], "mlflow_run_id": run_id,
                         "report": str((output / "comparison.json").relative_to(project))}
            save_json(receipt, completed)
            status = "processed"
        save_json(workspace / "latest.json", completed)
        print({**result, "training_status": status, **completed})
        return {**result, "training_status": status, **completed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    root = str(Path.cwd())
    if args.once:
        publication_watch(root)
    else:
        publication_watch.serve(name="catalogue-toutes-les-6-heures", interval=21600,
                                global_limit=1, parameters={"root": root})
