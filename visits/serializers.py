from rest_framework import serializers

from .models import VisitRequest, VisitApproval
from visitors.models import Appointment


class VisitRequestSerializer(serializers.ModelSerializer):

    class Meta:
        model = VisitRequest
        fields = "__all__"

        read_only_fields = (
            "request_id",
            "status",
            "created_by",
            "created_at",
            "updated_at",
        )


class VisitApprovalSerializer(serializers.ModelSerializer):

    class Meta:
        model = VisitApproval
        fields = "__all__"

        read_only_fields = (
            "approval_id",
            "approved_by",
            "approved_at",
        )


    def validate_appointment(self, appointment):

        print("====== APPROVAL DEBUG ======")
        print("Appointment ID:", appointment.appointment_id)
        print("Status:", appointment.status)

        if appointment.status.lower() != "pending":
            raise serializers.ValidationError(
                "This appointment is already processed."
            )

        return appointment


    def validate_approval_status(self, value):

        allowed_status = [
            "APPROVED",
            "REJECTED",
        ]

        value = value.upper()

        if value not in allowed_status:
            raise serializers.ValidationError(
                "approval_status must be APPROVED or REJECTED."
            )

        return value