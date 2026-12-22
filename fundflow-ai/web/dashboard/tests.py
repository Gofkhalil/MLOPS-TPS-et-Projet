from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class RoleAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.analyst = User.objects.create_user(username="analyst-test", password="test-only-password")
        cls.admin = User.objects.create_user(username="admin-test", password="test-only-password", is_staff=True)

    def test_analyst_can_view_financial_dashboard_but_not_mlops(self):
        self.client.force_login(self.analyst)
        with patch("dashboard.views._request_json", side_effect=[None, None]):
            self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("mlops_center")).status_code, 302)
        self.assertEqual(self.client.get(reverse("orange_download", args=["01_data_exploration.ows"])).status_code, 302)

    def test_admin_can_view_mlops_and_download_real_workflow(self):
        self.client.force_login(self.admin)
        with patch("dashboard.views._request_json", return_value={"status": "ok"}), \
             patch("dashboard.views._service_status", return_value={"up": True, "status": 200}):
            self.assertEqual(self.client.get(reverse("mlops_center")).status_code, 200)
        response = self.client.get(reverse("orange_download", args=["01_data_exploration.ows"]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/octet-stream")


