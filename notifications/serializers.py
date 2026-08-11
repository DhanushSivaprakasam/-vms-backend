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

    type = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)

    visitor_id = serializers.CharField(
        source="visitor.visitor_id",
        read_only=True
    )

    visitor_name = serializers.CharField(
        source="visitor.name",
        read_only=True
    )

    visitor_email = serializers.EmailField(
        source="visitor.email",
        read_only=True
    )

    department = serializers.CharField(
        source="visitor.department.department_name",
        read_only=True
    )

    purpose = serializers.CharField(
        source="visitor.purpose",
        read_only=True
    )

    appointment_id = serializers.CharField(
        source="appointment.appointment_id",
        read_only=True
    )

    visit_date = serializers.DateField(
        source="appointment.appointment_date",
        read_only=True
    )

    visit_time = serializers.TimeField(
        source="appointment.appointment_time",
        read_only=True
    )

    class Meta:
        model = Notification
        fields = [
            "notification_id",
            "title",
            "message",
            "type",
            "status",

            "visitor_id",
            "visitor_name",
            "visitor_email",
            "department",
            "purpose",

            "appointment_id",
            "visit_date",
            "visit_time",

            "is_read",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "notification_id",
            "created_at",
            "updated_at",
        ]

class NotificationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "user",
            "visitor",
            "appointment",
            "request",
            "title",
            "message",
            "type",
        ]

class NotificationUpdateSerializer(serializers.ModelSerializer):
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
