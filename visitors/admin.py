from django.contrib import admin
from .models import Visitor, VisitorDocument, VisitorBlacklist


@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = (
        'first_name', 
        'last_name', 
        'email', 
        'mobile_number', 
        'company_name', 
        'is_blacklisted', 
        'created_at'
    )
    search_fields = ('first_name', 'last_name', 'email', 'mobile_number', 'company_name')
    list_filter = ('is_blacklisted', 'created_at')
    ordering = ('first_name', 'last_name')
    readonly_fields = ('visitor_id', 'created_at', 'updated_at')


@admin.register(VisitorDocument)
class VisitorDocumentAdmin(admin.ModelAdmin):
    list_display = ('document_name', 'visitor', 'uploaded_at')
    search_fields = ('document_name', 'visitor__first_name', 'visitor__last_name')
    ordering = ('-uploaded_at',)
    readonly_fields = ('document_id', 'uploaded_at')


@admin.register(VisitorBlacklist)
class VisitorBlacklistAdmin(admin.ModelAdmin):
    list_display = ('visitor', 'blacklisted_by', 'blacklisted_at')
    search_fields = ('visitor__first_name', 'visitor__last_name', 'reason')
    ordering = ('-blacklisted_at',)
    readonly_fields = ('blacklist_id', 'blacklisted_at')
