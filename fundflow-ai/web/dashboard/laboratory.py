import csv
import io
import json
import re
import secrets
import zipfile
from decimal import Decimal
from datetime import date, timedelta
from pathlib import PurePath
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .models import LabRun, MobilePairingCode

MODES = [
    ("historical", "Historique"), ("manual", "Saisie manuelle"), ("whatif", "Simulation What-If"),
    ("backtest", "Backtesting"), ("batch", "Importer un fichier"),
]
MODE_NAMES = dict(MODES)
FIELDS = ("subscriptions_mad", "redemptions_mad", "fund_count")


class ScenarioForm(forms.Form):
    category = forms.CharField(max_length=80)
    date = forms.DateField()
    mode = forms.ChoiceField(choices=MODES[:3])
    subscriptions_mad = forms.DecimalField(required=False, min_value=0, max_value=10**15, max_digits=18, decimal_places=2)
    redemptions_mad = forms.DecimalField(required=False, min_value=0, max_value=10**15, max_digits=18, decimal_places=2)
    fund_count = forms.IntegerField(required=False, min_value=1, max_value=100000)
    explain = forms.ChoiceField(required=False, choices=[("", "Aucune"), ("shap", "SHAP"), ("lime", "LIME")])


class BacktestForm(forms.Form):
    category = forms.CharField(max_length=80)
    start = forms.DateField()
    end = forms.DateField()
    model = forms.ChoiceField(choices=[("regression", "Régression"), ("classification", "Direction"), ("risk", "Risque")])


def scenario_payload(form):
    clean = form.cleaned_data
    mode = clean["mode"]
    overrides = {}
    if mode != "historical":
        for field in FIELDS:
            value = clean[field]
            if value is not None:
                overrides[field] = float(value) if isinstance(value, Decimal) else value
        if not overrides:
            raise ValueError("Renseigne au moins une valeur de scénario.")
    return {"category": clean["category"], "date": clean["date"].isoformat(), "mode": mode,
            "overrides": overrides, "explain": clean["explain"] or None}


def request_lab(endpoint, payload):
    if not settings.FUNDFLOW_API_KEY:
        raise ValueError("Le service de prédiction n’est pas configuré.")
    request = Request(settings.LAB_API_BASE_URL + endpoint, data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json", "X-API-Key": settings.FUNDFLOW_API_KEY},
                      method="POST")
    try:
        with urlopen(request, timeout=120) as response:
            return json.load(response)
    except HTTPError as exc:
        try:
            detail = json.load(exc).get("detail")
        except (AttributeError, ValueError):
            detail = None
        if isinstance(detail, list):
            detail = "Les paramètres n’ont pas été acceptés par le moteur d’inférence."
        raise ValueError(detail or "L’API n’a pas pu traiter cette demande.") from exc
    except (URLError, OSError, TimeoutError) as exc:
        raise ValueError("Le service de prédiction est momentanément indisponible.") from exc


def _read_rows(upload):
    if not upload or upload.size > 512_000:
        raise ValueError("Choisis un fichier de 500 Ko maximum.")
    content = upload.read()
    extension = PurePath(upload.name).suffix.lower()
    if extension == ".csv":
        reader = csv.reader(io.StringIO(content.decode("utf-8-sig")))
        return list(reader)
    if extension == ".xlsx":
        from openpyxl import load_workbook
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            infos = archive.infolist()
            if len(infos) > 100 or sum(info.file_size for info in infos) > 4_000_000:
                raise ValueError("Le classeur décompressé est trop volumineux.")
        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=False, keep_links=False)
        try:
            sheet = workbook.active
            if sheet.max_row and sheet.max_row > 21 or sheet.max_column and sheet.max_column > 6:
                raise ValueError("Utilise au maximum 20 observations et 6 colonnes.")
            return list(sheet.iter_rows(max_row=22, max_col=6, values_only=True))
        finally:
            workbook.close()
    raise ValueError("Formats acceptés : CSV UTF-8 et XLSX.")


def read_batch(upload, observations):
    try:
        raw = _read_rows(upload)
    except (UnicodeError, csv.Error, zipfile.BadZipFile, KeyError, OSError) as exc:
        raise ValueError("Le fichier est illisible ou son contenu ne correspond pas au format.") from exc
    rows = [row for row in raw if any(value is not None and str(value).strip() for value in row)]
    if not 2 <= len(rows) <= 21:
        raise ValueError("Le fichier doit contenir un en-tête et de 1 à 20 observations.")
    names = [str(value).strip() for value in rows[0] if value is not None and str(value).strip()]
    if (len(set(names)) != len(names) or not {"category", "date"} <= set(names) or
            set(names) - {"category", "date", *FIELDS}):
        raise ValueError("Colonnes requises : category, date. Colonnes facultatives : " + ", ".join(FIELDS) + ".")
    validated = []
    for line, row in enumerate(rows[1:], start=2):
        if any(str(value).lstrip().startswith("=") for value in row):
            raise ValueError(f"Ligne {line} : les formules ne sont pas acceptées.")
        values = dict(zip(names, (v.date().isoformat() if hasattr(v, "date") else v for v in row)))
        values["mode"] = "manual" if any(values.get(field) not in ("", None) for field in FIELDS) else "historical"
        checked = ScenarioForm(values)
        if not checked.is_valid():
            raise ValueError(f"Ligne {line} : vérifie les champs {', '.join(checked.errors)}.")
        item = scenario_payload(checked)
        if item["date"] not in observations.get(item["category"], {}):
            raise ValueError(f"Ligne {line} : aucune publication dans la période disponible.")
        validated.append(item)
    return validated


def persist(user, mode, payload, result):
    return LabRun.objects.create(user=user, category=payload.get("category", ""), mode=mode,
                                 inputs=payload, result=result)


@login_required
@require_GET
def history(request):
    records = LabRun.objects.filter(user=request.user)
    category = request.GET.get("category", "").strip()[:80]
    try:
        since = date.fromisoformat(request.GET.get("since", ""))
    except ValueError:
        since = None
    if category:
        records = records.filter(category__icontains=category)
    if since:
        records = records.filter(created_at__date__gte=since)
    ids = [int(pk) for pk in request.GET.getlist("compare")[:2] if pk.isdecimal() and len(pk) <= 16]
    compare = LabRun.objects.filter(user=request.user, pk__in=ids)
    return render(request, "preview/history.html", {"screen": "history", "records": records[:50], "compare": compare,
                  "category": category, "since": since, "mode_names": MODE_NAMES})


@login_required
@require_GET
def download(request, pk):
    run = get_object_or_404(LabRun, pk=pk, user=request.user)
    result = JsonResponse({"mode": run.mode, "inputs": run.inputs, "result": run.result},
                          json_dumps_params={"ensure_ascii": False, "indent": 2})
    result["Content-Disposition"] = f'attachment; filename="fundflow-test-{run.pk}.json"'
    return result


@login_required
@require_GET
def sample(request):
    return HttpResponse("category,date,subscriptions_mad,redemptions_mad,fund_count\r\nActions,2026-11-20,,,\r\n",
                        content_type="text/csv", headers={"Content-Disposition": 'attachment; filename="fundflow-exemple.csv"'})


@login_required
@require_POST
def replay(request, pk):
    item = get_object_or_404(LabRun, pk=pk, user=request.user)
    targets = {"backtest": "backtest", "batch": "batch"}
    endpoint = "/api/v1/lab/" + targets.get(item.mode, "predict")
    try:
        result = request_lab(endpoint, item.inputs)
        run = persist(request.user, item.mode, item.inputs, result)
    except ValueError as exc:
        return render(request, "preview/history.html", {"screen": "history", "error": str(exc),
                      "records": LabRun.objects.filter(user=request.user)[:50]}, status=400)
    return redirect(reverse("lab_history") + f"?compare={item.pk}&compare={run.pk}")


@login_required
@require_http_methods(["GET", "POST"])
def pair_mobile(request):
    code = None
    if request.method == "POST":
        code = _issue_mobile_code(request.user)
    response = render(request, "preview/pair.html", {"screen": "history", "code": code})
    response["Cache-Control"] = "no-store"
    return response


def _mobile_digest(code):
    return salted_hmac("fundflow.mobile.pair.v1", code, algorithm="sha256").hexdigest()


def _issue_mobile_code(user):
    now = timezone.now()
    with transaction.atomic():
        get_user_model().objects.select_for_update().get(pk=user.pk)
        MobilePairingCode.objects.filter(expires_at__lte=now).delete()
        for _ in range(10):
            code = f"{secrets.randbelow(1_000_000):06d}"
            try:
                with transaction.atomic():
                    MobilePairingCode.objects.update_or_create(
                        user=user,
                        defaults={"digest": _mobile_digest(code), "expires_at": now + timedelta(minutes=5)},
                    )
            except IntegrityError:
                continue
            return code
    raise RuntimeError("Impossible de réserver un code mobile.")


def mobile_connect(request):
    if request.content_type != "application/json" or len(request.body) > 256:
        return JsonResponse({"error": "Format JSON attendu."}, status=400)
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeError):
        return JsonResponse({"error": "Format JSON attendu."}, status=400)
    code = data.get("code") if isinstance(data, dict) else None
    if not isinstance(code, str) or not re.fullmatch(r"[0-9]{6}", code):
        return JsonResponse({"error": "Saisis les six chiffres du code mobile."}, status=400)
    # The relay does not forward untrusted address headers.
    key = f"fundflow-mobile-pair:{request.META.get('REMOTE_ADDR', 'local')}"
    cache.add(key, 0, timeout=60)
    try:
        attempts = cache.incr(key)
    except ValueError:
        cache.add(key, 1, timeout=60)
        attempts = 1
    if attempts > 12:
        return JsonResponse({"error": "Trop de tentatives. Réessaie dans une minute."}, status=429)
    with transaction.atomic():
        match = (MobilePairingCode.objects.select_for_update(of=("self",)).filter(
            digest=_mobile_digest(code), expires_at__gt=timezone.now(), user__is_active=True,
        ).first())
        if match is None:
            return JsonResponse({"error": "Code invalide, expiré ou déjà utilisé."}, status=401)
        user_id = match.user_id
        match.delete()
    token = signing.dumps({"user": user_id}, salt="fundflow.mobile.lab.v1")
    return JsonResponse({"token": token}, headers={"Cache-Control": "no-store"})


def _mobile_user(request):
    scheme, _, code = request.headers.get("Authorization", "").partition(" ")
    if scheme != "Bearer" or not code or len(code) > 500:
        return None
    try:
        identity = signing.loads(code, salt="fundflow.mobile.lab.v1", max_age=1800)
    except signing.BadSignature:
        return None
    return get_user_model().objects.filter(pk=identity["user"], is_active=True).first()


def mobile_predict(request):
    # This endpoint only accepts a bearer credential. It never uses cookie auth.
    user = _mobile_user(request)
    if user is None:
        return JsonResponse({"error": "Code de connexion absent ou expiré."}, status=401)
    if request.content_type != "application/json" or len(request.body) > 4096:
        return JsonResponse({"error": "Format JSON attendu."}, status=400)
    try:
        values = json.loads(request.body)
        if not isinstance(values, dict):
            raise ValueError("Objet de paramètres attendu.")
        form = ScenarioForm(values)
        if not form.is_valid():
            raise ValueError("Vérifie les paramètres du test.")
        payload = scenario_payload(form)
        result = request_lab("/api/v1/lab/predict", payload)
        persist(user, payload["mode"], payload, result)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    response = JsonResponse(result)
    response["Cache-Control"] = "no-store"
    return response
