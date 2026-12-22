"""Isolated design preview backed by the existing market and prediction APIs."""

from collections import defaultdict
from math import isfinite

from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_http_methods

from .views import ROOT, _read_json, _request_json, mlops_context
from .laboratory import MODE_NAMES, MODES, BacktestForm, ScenarioForm, persist, read_batch, request_lab, scenario_payload


def _market_data():
    overview = _request_json("/api/v1/market/overview")
    history = _request_json("/api/v1/market/history?limit=312") or {}
    return overview, history.get("rows", [])


def _aggregate(rows, overview):
    expected = {row["category"] for row in overview.get("by_category", [])}
    dated = defaultdict(dict)
    for row in rows:
        value = row.get("net_assets_mad")
        if isinstance(value, (int, float)) and isfinite(value):
            dated[row["date"]][row["category"]] = value
    return [{"date": day, "value": sum(group.values()) / 1e9} for day, group in sorted(dated.items())
            if expected and set(group) == expected]


def _market_screen(request, screen):
    overview, rows = _market_data()
    return render(request, "preview/market.html", {
        "screen": screen,
        "overview": overview,
        "assets": overview["net_assets_mad"] / 1e9 if overview else None,
        "flow": overview["net_flow_mad"] / 1e9 if overview and overview["net_flow_mad"] is not None else None,
        "history": _aggregate(rows, overview or {}),
        "categories": sorted((overview or {}).get("by_category", []), key=lambda row: -row["market_share_pct"]),
    })


@login_required
@require_GET
def market(request):
    return _market_screen(request, "market")


@login_required
@require_GET
def mobile(request):
    return _market_screen(request, "mobile")


@login_required
@require_http_methods(["GET", "POST"])
def lab(request):
    overview, rows = _market_data()
    grouped = defaultdict(dict)
    for row in rows:
        grouped[row["category"]][row["date"]] = row
    choices = sorted(grouped)
    preferred = "Actions" if "Actions" in grouped else next(iter(choices), "")
    mode = request.GET.get("mode", "historical")
    if mode not in MODE_NAMES:
        mode = "historical"
    initial = {"category": preferred, "date": (overview or {}).get("date", ""), "model": "all",
               "start": "2026-01-01", "end": (overview or {}).get("date", ""), "explain": "",
               "subscriptions_mad": "", "redemptions_mad": "", "fund_count": ""}
    selection = {name: request.POST.get(name, default) for name, default in initial.items()}
    result = None
    run = None
    pending = None
    error = None
    status = 200
    if request.method == "POST":
        try:
            if mode == "batch":
                if request.POST.get("action") == "run":
                    rows = request.session.pop("lab_batch_preview", None)
                    if not rows:
                        raise ValueError("Charge et valide d’abord un fichier.")
                    payload = {"rows": rows}
                    result = request_lab("/api/v1/lab/batch", payload)
                else:
                    request.session.pop("lab_batch_preview", None)
                    pending = read_batch(request.FILES.get("file"), grouped)
                    request.session["lab_batch_preview"] = pending
            elif mode == "backtest":
                form = BacktestForm(request.POST)
                if not form.is_valid():
                    raise ValueError("Vérifie la catégorie, les dates et le modèle du backtest.")
                payload = {**form.cleaned_data, "start": form.cleaned_data["start"].isoformat(),
                           "end": form.cleaned_data["end"].isoformat()}
                result = request_lab("/api/v1/lab/backtest", payload)
            else:
                form = ScenarioForm({**request.POST.dict(), "mode": mode})
                if not form.is_valid():
                    raise ValueError("Vérifie les champs : " + ", ".join(form.errors) + ".")
                payload = scenario_payload(form)
                if payload["date"] not in grouped.get(payload["category"], {}):
                    raise ValueError("Choisis une date AMMC disponible pour cette catégorie.")
                result = request_lab("/api/v1/lab/predict", payload)
            if result:
                run = persist(request.user, mode, payload, result)
                if "predicted_net_flow_mad" in result:
                    result["flow_billions"] = result["predicted_net_flow_mad"] / 1e9
                    if "baseline" in result:
                        result["baseline_billions"] = result["baseline"]["predicted_net_flow_mad"] / 1e9
                        result["delta_billions"] = result["flow_billions"] - result["baseline_billions"]
        except ValueError as exc:
            error = str(exc)
            status = 400
    return render(request, "preview/lab.html", {
        "screen": "lab", "mode": mode, "modes": MODES, "selection": selection,
        "choices": choices, "observations": dict(grouped), "result": result,
        "error": error, "pending": pending, "run": run,
    }, status=status)


@login_required
@user_passes_test(lambda user: user.is_staff)
@require_GET
def ops(request):
    context = mlops_context()
    report = _read_json(ROOT / "reports" / "monitoring.json") or {}
    drift = sorted(report.get("rows", []), key=lambda row: row.get("psi", 0), reverse=True)
    context.update(screen="ops", drift=drift[:5], threshold=report.get("threshold"),
                   healthy=sum(bool(service["up"]) for service in context["services"]))
    return render(request, "preview/ops.html", context)
