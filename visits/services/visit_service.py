import logging

from django.db import transaction
from rest_framework.exceptions import ValidationError

from ..models import VisitRequest, VisitApproval
from visitors.models import Appointment

logger = logging.getLogger(__name__)


class VisitService:

    @staticmethod
    @transaction.atomic
    def create_visit_request(serializer, created_by):
        visit_request = serializer.save(created_by=created_by)
        return visit_request

    @staticmethod
    @transaction.atomic
    def create_approval(serializer, approved_by):
        request_obj = serializer.validated_data["request"]

        approval = serializer.save(approved_by=approved_by)

        request_obj.status = approval.approval_status
        request_obj.save(update_fields=["status"])

        appointment = None

        if approval.approval_status == VisitRequest.STATUS_APPROVED:
            appointment = Appointment.objects.create(
                visitor_id=request_obj.visitor,
                appointment_date=request_obj.visit_date,
                appointment_time=request_obj.expected_checkin,
                purpose=request_obj.purpose,
                remarks=approval.remarks,
                status="approved",
            )

            visitor = request_obj.visitor
            visitor.approval_status = "approved"
            visitor.save(update_fields=["approval_status"])

        return approval, appointment