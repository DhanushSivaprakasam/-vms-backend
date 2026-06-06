from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('action_time', 'action_type', 'entity_name', 'entity_id', 'action_by')
    search_fields = ('entity_name', 'entity_id', 'action_by__email')
    list_filter = ('action_type', 'entity_name', 'action_time')
    ordering = ('-action_time',)
    readonly_fields = (
        'audit_id', 
        'entity_name', 
        'entity_id', 
        'action_type', 
        'old_data', 
        'new_data', 
        'action_by', 
        'action_time'
    )

    # Make audit logs read-only in the Admin panel for security/compliance
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
