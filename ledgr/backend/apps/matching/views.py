from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.shortcuts import get_object_or_404
from apps.tenants.models import Organization
from apps.reconciliation.models import ReconciliationSession, MatchResult
from .tasks import run_matching_session


class StartMatchingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, slug, session_id):
        org = get_object_or_404(
            Organization, slug=slug,
            memberships__user=request.user, is_active=True
        )
        session = get_object_or_404(
            ReconciliationSession, id=session_id, organization=org
        )
        if session.status not in [
            ReconciliationSession.Status.DRAFT,
            ReconciliationSession.Status.REVIEW,
        ]:
            return Response(
                {"detail": f"Cannot start matching from status '{session.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        run_matching_session.delay(str(session.id))
        return Response({"detail": "Matching job started.", "session_id": str(session.id)})


class MatchExplainView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, slug, match_id):
        get_object_or_404(
            Organization, slug=slug,
            memberships__user=request.user, is_active=True
        )
        match = get_object_or_404(MatchResult, id=match_id)
        return Response({
            "match_id": str(match.id),
            "confidence": str(match.confidence),
            "matched_by": match.matched_by,
            "score_detail": match.score_detail,
            "bank_tx": {
                "id": str(match.bank_tx.id),
                "amount": str(match.bank_tx.amount),
                "date": str(match.bank_tx.date),
                "description": match.bank_tx.description,
            },
            "book_tx": {
                "id": str(match.book_tx.id),
                "amount": str(match.book_tx.amount),
                "date": str(match.book_tx.date),
                "description": match.book_tx.description,
            },
        })
