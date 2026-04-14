from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from apps.tenants.models import Organization
from .models import AuditEvent
from .serializers import AuditEventSerializer
from .service import verify_chain


class AuditEventListView(generics.ListAPIView):
    serializer_class = AuditEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        org = get_object_or_404(
            Organization,
            slug=self.kwargs["slug"],
            memberships__user=self.request.user,
            is_active=True,
        )
        return AuditEvent.objects.filter(organization=org)


class AuditVerifyView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, slug):
        org = get_object_or_404(
            Organization,
            slug=slug,
            memberships__user=request.user,
            is_active=True,
        )
        result = verify_chain(org)
        return Response(result)
