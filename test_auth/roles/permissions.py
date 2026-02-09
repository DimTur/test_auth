from rest_framework.permissions import BasePermission

from core.exceptions import PermissionDeniedError


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if not request.user.has_role("admin"):
            raise PermissionDeniedError("Admin access required")
        return True


class HasRole(BasePermission):
    codename = None

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if not request.user.has_role(self.codename):
            raise PermissionDeniedError(f"Role '{self.codename}' required")
        return True

    @classmethod
    def of(cls, codename: str):
        return type(f"HasRole_{codename}", (cls,), {"codename": codename})
