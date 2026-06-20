from rest_framework.permissions import BasePermission

class IsAdminRole(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        if not request.user.role:
            return False

        if not request.user.role.role_code.startswith("ADMIN_"):
            return False

        org_id = getattr(view, 'kwargs', {}).get('org_id')
        if org_id and getattr(request.user, 'organization', None):
            return request.user.organization.org_id == org_id

        return True