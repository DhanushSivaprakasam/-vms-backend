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
    def create_approval(serializer, approved_by):

        appointment = serializer.validated_data["appointment"]

        if appointment.status.lower() != "pending":
            raise ValidationError(
                {"message": "This appointment is already processed."}
            )

        approval_status = serializer.validated_data["approval_status"]
        remarks = serializer.validated_data.get("remarks")

        visitor = appointment.visitor_id

        if approval_status == "APPROVED":

            appointment.status = "approved"
            appointment.remarks = remarks

            appointment.save(
                update_fields=[
                    "status",
                    "remarks",
                ]
            )

            visitor.approval_status = "approved"

            visitor.save(
                update_fields=[
                    "approval_status"
                ]
            )

            _, qr_image = QRService.generate_qr(visitor)

            try:
                EmailService.send_approved_email(
                    visitor,
                    qr_image
                )

            except Exception:
                logger.exception(
                    "Failed approval email"
                )

            template_name = "Visitor Approved"
            notification_type = "visitor_approved"
            notification_status = "approved"

        else:

            appointment.status = "rejected"
            appointment.remarks = remarks

            appointment.save(
                update_fields=[
                    "status",
                    "remarks",
                ]
            )

            visitor.approval_status = "rejected"

            visitor.save(
                update_fields=[
                    "approval_status"
                ]
            )

            template_name = "Visitor Rejected"
            notification_type = "visitor_rejected"
            notification_status = "rejected"


        # CREATE VISIT APPROVAL RECORD
        approval = VisitApproval.objects.create(
            appointment=appointment,
            approved_by=approved_by,
            approval_status=approval_status,
            remarks=remarks,
        )


        try:
            # Updates the same bell-icon notification created when the
            # visitor was requested (status field changes to
            # approved/rejected) instead of creating a second row.
            NotificationService.notify_visitor_status(
                user=visitor.host,
                organization=visitor.org_id,
                visitor=visitor,
                status=notification_status,
                template_name=template_name,
                type=notification_type,
                context={
                    "visitor_name": visitor.name,
                    "fallback_message":
                        f"Your visit has been {approval_status.lower()}."
                },
                appointment=appointment,
            )

        except Exception:
            logger.exception(
                "Notification failed"
            )


        return approval, appointment