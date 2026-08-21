from django.contrib import admin
from .models import VisitorPass, VisitorEntry


@admin.register(VisitorPass)
class VisitorPassAdmin(admin.ModelAdmin):
    list_display = ('pass_number', 'request', 'issued_at', 'expires_at', 'status')
    search_fields = ('pass_number', 'request__request_id')
    list_filter = ('status', 'issued_at', 'expires_at')
    ordering = ('-issued_at',)
    readonly_fields = ('pass_id', 'issued_at')


@admin.register(VisitorEntry)
class VisitorEntryAdmin(admin.ModelAdmin):
    list_display = (
        'entry_id', 
        'request', 
        'gate_name', 
        'checkin_time', 
        'checkout_time', 
        'duration_minutes'
    )
    search_fields = ('gate_name', 'request__request_id')
    list_filter = ('gate_name', 'checkin_time', 'checkout_time')
    ordering = ('-checkin_time',)
    readonly_fields = ('entry_id',)
