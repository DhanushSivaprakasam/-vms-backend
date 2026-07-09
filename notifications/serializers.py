from rest_framework import serializers
from .models import Notification, NotificationTemplate, NotificationLog, NotificationPreference


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    email = serializers.BooleanField(source="email_alerts")
    sms = serializers.BooleanField(source="sms_alerts")
    push = serializers.BooleanField(source="push_notifications")
    visitor = serializers.BooleanField(source="visitor_approval_notifications")

    class Meta:
        model = NotificationPreference
        fields = ["email", "sms", "push", "visitor"]


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["notification_id", "title", "message", "is_read", "created_at"]
        read_only_fields = ["notification_id", "created_at"]


class NotificationCreateSerializer(serializers.ModelSerializer):
    """Used by admins/staff to send a notification to a specific user.
    `user` is the target user's user_id (e.g. "USER0001")."""

    class Meta:
        model = Notification
        fields = ["user", "title", "message"]


class NotificationUpdateSerializer(serializers.ModelSerializer):
    """Used to mark a single notification as read/unread."""

    class Meta:
        model = Notification
        fields = ["is_read"]


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = ["template_id", "template_name", "subject", "content", "created_at"]
        read_only_fields = ["template_id", "created_at"]


class NotificationLogSerializer(serializers.ModelSerializer):
    notification_title = serializers.CharField(source="notification.title", read_only=True)

    class Meta:
        model = NotificationLog
        fields = ["log_id", "notification", "notification_title", "status", "sent_at"]
        read_only_fields = fields
