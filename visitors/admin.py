from django.contrib import admin
from .models import Visitor, VisitorDocument, VisitorBlacklist


@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = (
        'visitor_id',
        'name', 
        'mobile', 
        'host',
        'approval_status',
        'created_at'
    )
    search_fields = ('visitor_id', 'name', 'mobile', 'purpose')
    list_filter = ('approval_status', 'created_at')
    ordering = ('visitor_id',)
    readonly_fields = ('visitor_id', 'created_at', 'updated_at')


@admin.register(VisitorDocument)
class VisitorDocumentAdmin(admin.ModelAdmin):
    list_display = ('document_name', 'visitor', 'uploaded_at')
    search_fields = ('document_name', 'visitor__name')
    ordering = ('-uploaded_at',)
    readonly_fields = ('document_id', 'uploaded_at')


@admin.register(VisitorBlacklist)
class VisitorBlacklistAdmin(admin.ModelAdmin):
    list_display = ('visitor', 'blacklisted_by', 'blacklisted_at')
    search_fields = ('visitor__name', 'reason')
    ordering = ('-blacklisted_at',)
    readonly_fields = ('blacklist_id', 'blacklisted_at')
