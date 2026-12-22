import io
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import signing
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.utils import timezone
from openpyxl import Workbook

from .laboratory import read_batch
from .models import LabRun, MobilePairingCode


class LaboratoryTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.owner = users.create_user(username="lab-owner")
        self.other = users.create_user(username="lab-other")
        self.client.force_login(self.owner)

    def test_history_export_and_replay_are_private(self):
        run = LabRun.objects.create(user=self.other, mode="historical", category="Actions",
                                    inputs={"category": "Actions"}, result={"request_id": "example"})
        self.assertEqual(self.client.get(f"/lab/history/{run.pk}/export/").status_code, 404)
        self.assertEqual(self.client.post(f"/lab/history/{run.pk}/replay/").status_code, 404)

    @patch("dashboard.laboratory.request_lab", return_value={"request_id": "example"})
    def test_mobile_requires_a_bearer_and_records_the_owner(self, request_lab):
        data = {"mode": "historical", "category": "Actions", "date": "2026-11-20"}
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post("/mobile-api/predict/", data, content_type="application/json").status_code, 401)
        token = signing.dumps({"user": self.owner.pk}, salt="fundflow.mobile.lab.v1")
        response = client.post("/mobile-api/predict/", data, content_type="application/json",
                               headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(LabRun.objects.get().user, self.owner)
        self.assertEqual(request_lab.call_count, 1)

    def test_xlsx_import_validates_real_category_and_date(self):
        workbook = Workbook()
        workbook.active.append(["category", "date", "redemptions_mad"])
        workbook.active.append(["Actions", "2026-11-20", 100])
        stream = io.BytesIO()
        workbook.save(stream)
        observed = {"Actions": {"2026-11-20": {}}}
        rows = read_batch(SimpleUploadedFile("test.xlsx", stream.getvalue()), observed)
        self.assertEqual(rows[0]["mode"], "manual")
        self.assertEqual(rows[0]["overrides"]["redemptions_mad"], 100)
        with self.assertRaisesRegex(ValueError, "aucune publication"):
            read_batch(SimpleUploadedFile("test.xlsx", stream.getvalue()), {})

    @patch("dashboard.laboratory.secrets.randbelow", side_effect=[42, 43])
    @patch("dashboard.laboratory.request_lab", return_value={"request_id": "example"})
    def test_pairing_uses_six_digits_once_and_rejects_expired_codes(self, request_lab, _random):
        cache.delete("fundflow-mobile-pair:127.0.0.1")
        pair = self.client.post("/lab/mobile/")
        code = pair.context["code"]
        self.assertEqual(code, "000042")
        self.assertNotEqual(MobilePairingCode.objects.get().digest, code)
        phone = Client(enforce_csrf_checks=True)

        def redeem(value):
            return phone.post("/mobile-api/connect/", {"code": value}, content_type="application/json")

        session = redeem(code)
        self.assertEqual(session.status_code, 200)
        self.assertEqual(redeem(code).status_code, 401)
        second = self.client.post("/lab/mobile/").context["code"]
        MobilePairingCode.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(redeem(second).status_code, 401)
        self.assertEqual(redeem("1234").status_code, 400)
        response = phone.post("/mobile-api/predict/", {"mode": "historical", "category": "Actions",
                                                       "date": "2026-11-20"}, content_type="application/json",
                              headers={"Authorization": "Bearer " + session.json()["token"]})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(LabRun.objects.get().user, self.owner)
        self.assertEqual(request_lab.call_count, 1)
