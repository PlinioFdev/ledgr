from django.urls import path
from .views import AuditEventListView, AuditVerifyView

urlpatterns = [
    path("<slug:slug>/audit/", AuditEventListView.as_view(), name="audit-list"),
    path("<slug:slug>/audit/verify/", AuditVerifyView.as_view(), name="audit-verify"),
]
