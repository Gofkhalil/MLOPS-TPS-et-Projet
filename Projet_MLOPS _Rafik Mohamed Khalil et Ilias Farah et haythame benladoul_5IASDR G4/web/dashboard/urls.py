from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from . import views
from . import preview
from . import laboratory
urlpatterns=[
 path("",views.landing,name="landing"),
 path("dashboard/",preview.market,name="dashboard"),
 path("dashboard/legacy/",views.dashboard,name="legacy_dashboard"),
 path("lab/",preview.lab,name="lab"),
 path("lab/history/",laboratory.history,name="lab_history"),
 path("lab/sample/",laboratory.sample,name="lab_sample"),
 path("lab/mobile/",laboratory.pair_mobile,name="lab_pair"),
 path("mobile-api/connect/",csrf_exempt(require_POST(laboratory.mobile_connect)),name="mobile_connect"),
 path("mobile-api/predict/",csrf_exempt(require_POST(laboratory.mobile_predict)),name="mobile_predict"),
 path("lab/history/<int:pk>/export/",laboratory.download,name="lab_download"),
 path("lab/history/<int:pk>/replay/",laboratory.replay,name="lab_replay"),
 path("preview/", preview.market, name="preview_market"),
 path("preview/lab/", preview.lab, name="preview_lab"),
 path("preview/ops/", preview.ops, name="preview_ops"),
 path("preview/mobile/", preview.mobile, name="preview_mobile"),
 path("admin/ops/",preview.ops,name="mlops_center"),
 path("admin/ops/legacy/",views.mlops_center,name="mlops_legacy"),
 path("admin/ops/orange/<str:filename>/",views.download_orange_workflow,name="orange_download"),
]
