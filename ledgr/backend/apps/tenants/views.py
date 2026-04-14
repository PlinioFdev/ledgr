from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from apps.authentication.models import User
from .models import Organization, Membership
from .serializers import (
    OrganizationSerializer,
    OrganizationCreateSerializer,
    MembershipSerializer,
    InviteMemberSerializer,
)


class OrganizationCreateView(generics.CreateAPIView):
    serializer_class = OrganizationCreateSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        org = serializer.save()
        Membership.objects.create(
            user=self.request.user,
            organization=org,
            role=Membership.Role.ADMIN,
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        org = Organization.objects.get(slug=serializer.data["slug"])
        return Response(OrganizationSerializer(org).data, status=status.HTTP_201_CREATED)


class OrganizationDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    lookup_field = "slug"

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return OrganizationCreateSerializer
        return OrganizationSerializer

    def get_queryset(self):
        return Organization.objects.filter(
            memberships__user=self.request.user,
            is_active=True,
        )


class MemberListView(generics.ListAPIView):
    serializer_class = MembershipSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        org = get_object_or_404(
            Organization,
            slug=self.kwargs["slug"],
            memberships__user=self.request.user,
            is_active=True,
        )
        return Membership.objects.filter(organization=org).select_related("user")


class InviteMemberView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, slug):
        org = get_object_or_404(
            Organization,
            slug=slug,
            memberships__user=request.user,
            is_active=True,
        )
        serializer = InviteMemberSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        role = serializer.validated_data["role"]

        user = User.objects.filter(email=email).first()
        if not user:
            return Response(
                {"detail": "No user found with this email."},
                status=status.HTTP_404_NOT_FOUND,
            )

        membership, created = Membership.objects.get_or_create(
            user=user,
            organization=org,
            defaults={"role": role, "invited_by": request.user},
        )

        if not created:
            return Response(
                {"detail": "User is already a member of this organization."},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(MembershipSerializer(membership).data, status=status.HTTP_201_CREATED)
