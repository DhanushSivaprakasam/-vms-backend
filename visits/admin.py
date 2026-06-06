from django.contrib import admin
from .models import VisitRequest, VisitApproval


@admin.register(VisitRequest)
class VisitRequestAdmin(admin.ModelAdmin):
    list_display = (
        'visitor', 
        'host_user', 
        'visit_date', 
        'expected_checkin', 
        'expected_checkout', 
        'status', 
        'created_at'
    )
    search_fields = ('visitor__first_name', 'visitor__last_name', 'host_user__email', 'purpose')
    list_filter = ('status', 'visit_date', 'created_at')
    ordering = ('-visit_date', '-created_at')
    readonly_fields = ('request_id', 'created_at', 'updated_at')


@admin.register(VisitApproval)
class VisitApprovalAdmin(admin.ModelAdmin):
    list_display = ('request', 'approved_by', 'approval_status', 'approved_at')
    search_fields = ('request__request_id', 'approved_by__email', 'remarks')
    list_filter = ('approval_status', 'approved_at')
    ordering = ('-approved_at',)
    readonly_fields = ('approval_id', 'approved_at')
