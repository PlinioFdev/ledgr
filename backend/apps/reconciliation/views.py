from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from apps.tenants.models import Organization
from .models import ReconciliationSession, MatchResult
from .serializers import (
    ReconciliationSessionSerializer,
    ReconciliationSessionCreateSerializer,
    MatchResultSerializer,
)


def get_org_or_404(request, slug):
    return get_object_or_404(
        Organization,
        slug=slug,
        memberships__user=request.user,
        is_active=True,
    )


class SessionListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ReconciliationSessionCreateSerializer
        return ReconciliationSessionSerializer

    def get_queryset(self):
        org = get_org_or_404(self.request, self.kwargs["slug"])
        return ReconciliationSession.objects.filter(organization=org)

    def perform_create(self, serializer):
        org = get_org_or_404(self.request, self.kwargs["slug"])
        serializer.save(organization=org, created_by=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        instance = ReconciliationSession.objects.get(id=serializer.instance.id)
        return Response(
            ReconciliationSessionSerializer(instance).data,
            status=status.HTTP_201_CREATED
        )


class SessionDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ReconciliationSessionSerializer

    def get_object(self):
        org = get_org_or_404(self.request, self.kwargs["slug"])
        return get_object_or_404(
            ReconciliationSession,
            id=self.kwargs["session_id"],
            organization=org,
        )


class SessionStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, slug, session_id):
        org = get_org_or_404(request, slug)
        session = get_object_or_404(ReconciliationSession, id=session_id, organization=org)

        from apps.transactions.models import Transaction
        total = Transaction.objects.filter(session=session, side=Transaction.Side.BANK).count()
        matched = MatchResult.objects.filter(
            session=session,
            status__in=[MatchResult.Status.AUTO_MATCHED, MatchResult.Status.MANUALLY_MATCHED]
        ).count()
        pending = MatchResult.objects.filter(session=session, status=None).count()

        return Response({
            "session_id": str(session.id),
            "status": session.status,
            "total_bank_transactions": total,
            "matched": matched,
            "pending_review": Transaction.objects.filter(
                session=session, status=Transaction.Status.PENDING_REVIEW
            ).count(),
            "unmatched": Transaction.objects.filter(
                session=session, status=Transaction.Status.UNMATCHED
            ).count(),
            "match_rate": round((matched / total * 100), 2) if total > 0 else 0,
        })


class MatchResultListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = MatchResultSerializer

    def get_queryset(self):
        org = get_org_or_404(self.request, self.kwargs["slug"])
        session = get_object_or_404(
            ReconciliationSession,
            id=self.kwargs["session_id"],
            organization=org,
        )
        return MatchResult.objects.filter(session=session).select_related(
            "bank_tx", "book_tx"
        )
