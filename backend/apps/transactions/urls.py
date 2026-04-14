from django.urls import path
from .views import TransactionListCreateView

urlpatterns = [
    path(
        "<slug:slug>/sessions/<uuid:session_id>/transactions/",
        TransactionListCreateView.as_view(),
        name="transaction-list-create"
    ),
]
