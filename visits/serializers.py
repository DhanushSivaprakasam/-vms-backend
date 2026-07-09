from rest_framework import serializers
from .models import VisitRequest, VisitApproval


class VisitRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = VisitRequest
        fields = "__all__"
        read_only_fields = ("request_id", "status", "created_by", "created_at", "updated_at")


class VisitApprovalSerializer(serializers.ModelSerializer):
    class Meta:
        model = VisitApproval
        fields = "__all__"
        read_only_fields = ("approval_id", "approved_by", "approved_at")

    def validate_request(self, request):
        if request.status != VisitRequest.STATUS_PENDING:
            raise serializers.ValidationError(
                "This visit request is already processed."
            )
        return request

    def validate_approval_status(self, value):
        allowed = [VisitRequest.STATUS_APPROVED, VisitRequest.STATUS_REJECTED]
        if value.upper() not in allowed:
            raise serializers.ValidationError(
                "approval_status must be APPROVED or REJECTED."
            )
        return value.upper()