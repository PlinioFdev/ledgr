from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from apps.tenants.models import Organization
from apps.reconciliation.models import ReconciliationSession
from .models import Transaction
from .serializers import TransactionSerializer


class TransactionListCreateView(generics.ListCreateAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_session(self):
        org = get_object_or_404(
            Organization,
            slug=self.kwargs["slug"],
            memberships__user=self.request.user,
            is_active=True,
        )
        return get_object_or_404(
            ReconciliationSession,
            id=self.kwargs["session_id"],
            organization=org,
        )

    def get_queryset(self):
        session = self.get_session()
        return Transaction.objects.filter(session=session)

    def perform_create(self, serializer):
        session = self.get_session()
        serializer.save(
            organization=session.organization,
            session=session,
        )
