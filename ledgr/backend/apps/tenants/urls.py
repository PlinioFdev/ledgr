from django.urls import path
from .views import OrganizationCreateView, OrganizationDetailView, MemberListView, InviteMemberView

urlpatterns = [
    path("", OrganizationCreateView.as_view(), name="organization-create"),
    path("<slug:slug>/", OrganizationDetailView.as_view(), name="organization-detail"),
    path("<slug:slug>/members/", MemberListView.as_view(), name="member-list"),
    path("<slug:slug>/invite/", InviteMemberView.as_view(), name="member-invite"),
]
