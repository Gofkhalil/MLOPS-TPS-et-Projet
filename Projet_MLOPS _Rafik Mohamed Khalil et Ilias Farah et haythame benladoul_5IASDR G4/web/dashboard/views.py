import json
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import FileResponse, Http404
from django.shortcuts import render
from django.views.decorators.http import require_GET


ROOT = Path(__file__).resolve().parents[2]


def _request_json(path, *, data=None, headers=None):
    body = json.dumps(data).encode("utf-8") if data is not None else None
    request = Request(settings.API_BASE_URL + path, data=body, headers=headers or {},
                      method="POST" if body is not None else "GET")
    try:
        with urlopen(request, timeout=4) as response:
            return json.loads(response.read())
    except (URLError, TimeoutError, ValueError, OSError):
        return None


def _service_status(url, *, host=None):
    request = Request(url, headers={"Host": host} if host else {})
    try:
        with urlopen(request, timeout=1.5) as response:
            return {"up": 200 <= response.status < 400, "status": response.status}
    except (URLError, TimeoutError, OSError):
        return {"up": False, "status": None}


def landing(request):
    return render(request, "dashboard/landing.html")


@login_required
def dashboard(request):
    overview = _request_json("/api/v1/market/overview")
    history = _request_json("/api/v1/market/history?limit=120")
    forecasts = []
    if overview and settings.FUNDFLOW_API_KEY:
        for category in overview.get("by_category", []):
            forecast = _request_json(
                "/api/v1/predict",
                data={"date": overview["date"], "category": category["category"]},
                headers={"X-API-Key": settings.FUNDFLOW_API_KEY,
                         "Content-Type": "application/json"},
            )
            if forecast:
                forecasts.append(forecast)
    return render(request, "dashboard/dashboard.html", {
        "overview": overview, "history": history, "forecasts": forecasts,
        "api_base": settings.API_BASE_URL, "is_admin": request.user.is_staff,
    })


@login_required
@user_passes_test(lambda user: user.is_staff)
def mlops_center(request):
    return render(request, "dashboard/mlops.html", mlops_context())


def mlops_context():
    health = _request_json("/health")
    report_dir = ROOT / "reports"
    gate = _read_json(report_dir / "quality_gate.json")
    test = _read_json(report_dir / "test_metrics.json")
    orange_files = sorted((ROOT / "orange" / "workflows").glob("*.ows"))
    services = [
        {"name": "API FastAPI", "url": "http://localhost:8000/health",
         "state": "En ligne" if health else "Hors ligne", "up": bool(health), "role": "API financière"},
        {"name": "MLflow", "url": "http://localhost:5001/",
         **_service_status(settings.MLFLOW_URL, host="localhost:5001"), "role": "Runs et registre"},
        {"name": "Prefect", "url": "http://localhost:4200/",
         **_service_status(settings.PREFECT_URL + "/api/health"), "role": "Orchestration"},
    ]
    for service in services[1:]:
        service["state"] = "En ligne" if service["up"] else "Hors ligne"
    return {
        "services": services, "gate": gate, "test_metrics": test,
        "orange_files": orange_files, "user_count": User.objects.count(),
        "dvc_lock_present": (ROOT / "dvc.lock").is_file(), "is_admin": True,
    }


@login_required
@user_passes_test(lambda user: user.is_staff)
@require_GET
def download_orange_workflow(request, filename):
    if Path(filename).name != filename or not filename.endswith(".ows"):
        raise Http404
    path = ROOT / "orange" / "workflows" / filename
    if not path.is_file():
        raise Http404
    return FileResponse(path.open("rb"), as_attachment=True, filename=filename)


def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
