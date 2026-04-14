from django.urls import path
from .views import StartMatchingView, MatchExplainView

urlpatterns = [
    path("<slug:slug>/sessions/<uuid:session_id>/start/", StartMatchingView.as_view(), name="matching-start"),
    path("<slug:slug>/matches/<uuid:match_id>/explain/", MatchExplainView.as_view(), name="match-explain"),
]
