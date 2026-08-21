from django.contrib import admin
from .models import Notification, NotificationTemplate, NotificationLog, NotificationPreference


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'is_read', 'created_at')
    search_fields = ('title', 'message', 'user__email')
    list_filter = ('is_read', 'created_at')
    ordering = ('-created_at',)
    readonly_fields = ('notification_id', 'created_at')


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ('template_name', 'subject', 'created_at')
    search_fields = ('template_name', 'subject', 'content')
    ordering = ('template_name',)
    readonly_fields = ('template_id', 'created_at')


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ('log_id', 'notification', 'status', 'sent_at')
    search_fields = ('notification__title', 'status')
    list_filter = ('status', 'sent_at')
    ordering = ('-sent_at',)
    readonly_fields = ('log_id', 'sent_at')


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'email_alerts', 'sms_alerts', 'push_notifications',
        'visitor_approval_notifications', 'updated_at',
    )
    search_fields = ('user__email',)
    list_filter = ('email_alerts', 'sms_alerts', 'push_notifications', 'visitor_approval_notifications')
    ordering = ('user__email',)
    readonly_fields = ('preference_id', 'created_at', 'updated_at')
