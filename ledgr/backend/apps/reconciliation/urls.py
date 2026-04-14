from django.urls import path
from .views import SessionListCreateView, SessionDetailView, SessionStatsView

urlpatterns = [
    path("<slug:slug>/sessions/", SessionListCreateView.as_view(), name="session-list-create"),
    path("<slug:slug>/sessions/<uuid:session_id>/", SessionDetailView.as_view(), name="session-detail"),
    path("<slug:slug>/sessions/<uuid:session_id>/stats/", SessionStatsView.as_view(), name="session-stats"),
]
