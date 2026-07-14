import logging

from django.db import transaction
from rest_framework.exceptions import ValidationError

from ..models import VisitRequest, VisitApproval
from visitors.models import Appointment
from visitors.services.qr_services import QRService
from visitors.services.email_services import EmailService
from notifications.services import NotificationService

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

        # Defense-in-depth: the serializer already checks this, but the
        # service must never trust the caller and must be safe to reuse
        # from anywhere (admin action, management command, etc.).
        if request_obj.status != VisitRequest.STATUS_PENDING:
            raise ValidationError({"message": "This visit request is already processed."})

        approval = serializer.save(approved_by=approved_by)

        request_obj.status = approval.approval_status
        request_obj.save(update_fields=["status"])

        visitor = request_obj.visitor

        # Reuse the Appointment already created for this visitor instead of
        # creating a second one. A visitor registered with
        # registration_type="appointment" already has a "pending" Appointment
        # row (see VisitorService.create_visitor) — creating another one here
        # produced duplicate appointment records for the same visit.
        appointment = (
            Appointment.objects
            .filter(visitor_id=visitor, status="pending")
            .order_by("-created_at")
            .first()
        )

        if appointment is None:
            appointment = Appointment.objects.create(
                visitor_id=visitor,
                appointment_date=request_obj.visit_date,
                appointment_time=request_obj.expected_checkin,
                purpose=request_obj.purpose,
            )

        if approval.approval_status == VisitRequest.STATUS_APPROVED:
            appointment.status = "approved"
            appointment.remarks = approval.remarks
            appointment.save(update_fields=["status", "remarks"])

            visitor.approval_status = "approved"
            visitor.save(update_fields=["approval_status"])

            _, qr_image = QRService.generate_qr(visitor)
            try:
                EmailService.send_approved_email(visitor, qr_image)
            except Exception:
                logger.exception(
                    "Failed to send approval email to visitor=%s", visitor.visitor_id
                )

            template_name = "Visitor Approved"

        else:
            appointment.status = "rejected"
            appointment.remarks = approval.remarks
            appointment.save(update_fields=["status", "remarks"])

            visitor.approval_status = "rejected"
            visitor.save(update_fields=["approval_status"])

            try:
                EmailService.send_rejected_email(visitor)
            except Exception:
                logger.exception(
                    "Failed to send rejection email to visitor=%s", visitor.visitor_id
                )

            template_name = "Visitor Rejected"

        # In-app notification to the host, same as the /appointments/ flow.
        # Wrapped so a notification failure never breaks the approval itself.
        try:
            NotificationService.send(
                user=visitor.host,
                organization=visitor.org_id,
                template_name=template_name,
                context={"visitor_name": visitor.name},
                category="visitor_approval",
            )
        except Exception:
            logger.exception(
                "Failed to send '%s' notification to user=%s",
                template_name, getattr(visitor.host, "user_id", None),
            )

        return approval, appointment