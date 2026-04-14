from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.conf import settings
from django.conf.urls.static import static


def health_check(request):
    return JsonResponse({"status": "ok", "service": "ledgr-api"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", health_check, name="health-check"),
    path("api/v1/auth/", include("apps.authentication.urls")),
    path("api/v1/organizations/", include("apps.tenants.urls")),
    path("api/v1/organizations/", include("apps.ingestion.urls")),
    path("api/v1/organizations/", include("apps.reconciliation.urls")),
    path("api/v1/organizations/", include("apps.matching.urls")),
    path("api/v1/organizations/", include("apps.transactions.urls")),
    path("api/v1/rules/", include("apps.rules.urls")),
    path("api/v1/organizations/", include("apps.audit.urls")),
    path("api/v1/intelligence/", include("apps.intelligence.urls")),
    path("api/v1/reports/", include("apps.reports.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
