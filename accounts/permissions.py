from rest_framework.permissions import BasePermission

class IsAdminRole(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        if not request.user.role:
            return False

        if request.user.role.role_name.upper() != "ADMIN":
            return False

        org_id = view.kwargs.get("org_id")

        if org_id and request.user.org_id:
            return request.user.org_id.org_id == org_id

        return True
    