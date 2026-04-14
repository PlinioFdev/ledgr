from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.shortcuts import get_object_or_404
from apps.tenants.models import Organization
from apps.reconciliation.models import ReconciliationSession
from .models import UploadedFile
from .serializers import FileUploadSerializer, UploadedFileSerializer
from .tasks import process_uploaded_file


class FileUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, slug, session_id):
        org = get_object_or_404(
            Organization, slug=slug,
            memberships__user=request.user, is_active=True
        )
        session = get_object_or_404(ReconciliationSession, id=session_id, organization=org)

        serializer = FileUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded_file = UploadedFile.objects.create(
            organization=org,
            session=session,
            side=serializer.validated_data["side"],
            original_name=serializer.validated_data["file"].name,
            file=serializer.validated_data["file"],
            column_map=serializer.validated_data.get("column_map", {}),
            uploaded_by=request.user,
        )

        process_uploaded_file.delay(str(uploaded_file.id))

        return Response(
            UploadedFileSerializer(uploaded_file).data,
            status=status.HTTP_201_CREATED
        )

    def get(self, request, slug, session_id):
        org = get_object_or_404(
            Organization, slug=slug,
            memberships__user=request.user, is_active=True
        )
        session = get_object_or_404(ReconciliationSession, id=session_id, organization=org)
        files = UploadedFile.objects.filter(session=session)
        return Response(UploadedFileSerializer(files, many=True).data)
