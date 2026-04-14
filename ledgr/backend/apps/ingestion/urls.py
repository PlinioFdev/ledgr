from django.urls import path
from .views import FileUploadView

urlpatterns = [
    path(
        "<slug:slug>/sessions/<uuid:session_id>/upload/",
        FileUploadView.as_view(),
        name="file-upload"
    ),
]
