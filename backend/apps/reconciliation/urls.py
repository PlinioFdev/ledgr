from django.urls import path
from .views import SessionListCreateView, SessionDetailView, SessionStatsView, MatchResultListView

urlpatterns = [
    path("<slug:slug>/sessions/", SessionListCreateView.as_view(), name="session-list-create"),
    path("<slug:slug>/sessions/<uuid:session_id>/", SessionDetailView.as_view(), name="session-detail"),
    path("<slug:slug>/sessions/<uuid:session_id>/stats/", SessionStatsView.as_view(), name="session-stats"),
    path("<slug:slug>/sessions/<uuid:session_id>/matches/", MatchResultListView.as_view(), name="match-result-list"),
]
