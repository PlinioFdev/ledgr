from rest_framework.permissions import BasePermission


class IsOrgMember(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.org)


class IsOrgAdmin(BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated and request.org):
            return False
        # Será implementado quando Membership estiver pronto
        return True
