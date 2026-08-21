# import logging

# from django.db import transaction
# from django.utils import timezone
# from rest_framework.exceptions import ValidationError

# from ..models import Visitor, Appointment
# from .qr_services import QRService
# from .email_services import EmailService
# from notifications.services import NotificationService

# logger = logging.getLogger(__name__)


# class VisitorService:

#     @staticmethod
#     @transaction.atomic
#     def create_visitor(serializer, organization):
#         validated_data = serializer.validated_data.copy()

#         appointment_date = validated_data.pop("appointment_date", None)
#         appointment_time = validated_data.pop("appointment_time", None)
#         validated_data.pop("org_id", None)

#         visitor = Visitor.objects.create(**validated_data, org_id=organization)

#         appointment = None

#         if visitor.registration_type == "appointment":
#             appointment = Appointment.objects.create(
#                 visitor_id=visitor,
#                 appointment_date=appointment_date,
#                 appointment_time=appointment_time,
#                 purpose=visitor.purpose
#             )

#             EmailService.send_pending_email(visitor)

#         # In-app notification to the host so they see it appear in the
#         # bell/notification feed immediately, independent of email delivery.
#         VisitorService._notify(
#             user=visitor.host,
#             organization=organization,
#             template_name="Visitor Created",
#             context={
#                 "visitor_name": visitor.name,
#                 "host_name": visitor.host.first_name if visitor.host else "",
#                 "appointment_date": str(appointment_date) if appointment_date else "",
#             },
#             category="visitor_registration",
#         )

#         return visitor, appointment
#     @transaction.atomic
#     @staticmethod
#     def approve_or_reject(appointment, status):
#         if appointment.status != "pending":
#             raise ValidationError({"message": "Appointment already processed."})

#         appointment.status = status
#         appointment.save(update_fields=["status"])

#         visitor = appointment.visitor_id
#         visitor.approval_status = status
#         visitor.save(update_fields=["approval_status"])

#         if status == "approved":
#             _, qr_image = QRService.generate_qr(visitor)
#             try:
#                 EmailService.send_approved_email(visitor, qr_image)
#             except Exception:
#                 logger.exception(
#                         "Failed to send approval email to visitor=%s", visitor.visitor_id
#                 )
#             template_name = "Visitor Approved"
#         else:
#             try:
#                 EmailService.send_rejected_email(visitor)
#             except Exception:
#                 logger.exception(
#             "Failed to send rejection email to visitor=%s", visitor.visitor_id
#             )
#             template_name = "Visitor Rejected"

#         # Notify the host that the decision was recorded.
#         VisitorService._notify(
#             user=visitor.host,
#             organization=visitor.org_id,
#             template_name=template_name,
#             context={"visitor_name": visitor.name},
#             category="visitor_approval",
#         )

#         return appointment

#     @staticmethod
#     def allow_visitor_inside(visitor, approval_code):
#         try:
#             visitor = Visitor.objects.get(approval_code=approval_code)
#         except Visitor.DoesNotExist:
#             raise ValidationError({"message": "Invalid QR Code"})

#         if visitor.approval_status != "approved":
#             raise ValidationError({"message": "Visitor is not approved"})

#         if visitor.check_in:
#             raise ValidationError({"message": "Visitor already checked in"})

#         visitor.check_in = timezone.now()
#         visitor.security_permission = "allowed"
#         visitor.save(update_fields=["check_in", "security_permission"])

#         VisitorService._notify(
#             user=visitor.host,
#             organization=visitor.org_id,
#             template_name="Visitor Checked In",
#             context={"visitor_name": visitor.name},
#             category="visitor_checkin",
#         )

#         return visitor

#     @staticmethod
#     def checkout_visitor(visitor):
#         if not visitor.check_in:
#             raise ValidationError({"message": "Visitor has not checked in."})

#         if visitor.check_out:
#             raise ValidationError({"message": "Visitor has already checked out."})

#         visitor.check_out = timezone.now()
#         visitor.save(update_fields=["check_out"])

#         VisitorService._notify(
#             user=visitor.host,
#             organization=visitor.org_id,
#             template_name="Visitor Checked Out",
#             context={"visitor_name": visitor.name},
#             category="visitor_checkout",
#         )

#         return visitor

#     @staticmethod
#     def _notify(user, organization, template_name, context, category):
#         """
#         Wraps NotificationService.send so a notification failure (e.g. a
#         misconfigured template, or a transient logging error) never breaks
#         the visitor workflow itself. Visitor creation / approval / check-in
#         / check-out must always succeed even if the notification side-effect
#         fails.
#         """
#         try:
#             NotificationService.send(
#                 user=user,
#                 organization=organization,
#                 template_name=template_name,
#                 context=context,
#                 category=category,
#             )
#         except Exception:
#             logger.exception(
#                 "Failed to send '%s' notification to user=%s",
#                 template_name, getattr(user, "user_id", None),
#             )


import logging

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from visits.models import VisitRequest, VisitApproval

from ..models import Visitor, Appointment
from .qr_services import QRService
from .email_services import EmailService
from notifications.services import NotificationService



logger = logging.getLogger(__name__)


class VisitorService:

    @staticmethod
    @transaction.atomic
    def create_visitor(serializer, organization, created_by):
        validated_data = serializer.validated_data.copy()

        appointment_time = validated_data.pop("appointment_time", None)

        appointment_date = validated_data.pop("appointment_date", None)
        validated_data.pop("org_id", None)

        print("DATE =", appointment_date)

        print(validated_data)

        visitor = Visitor.objects.create(**validated_data, org_id=organization)
        print("========== BEFORE VISIT REQUEST ==========")

        visit_request = VisitRequest.objects.create(
            visitor=visitor,
            host_user=visitor.host,
            purpose=visitor.purpose,
            visit_date=appointment_date,
            expected_checkin=appointment_time,
            expected_checkout=appointment_time,
            created_by=created_by,
        )

    
        print("========== AFTER VISIT REQUEST ==========")
        print("AFTER CREATE:", visitor.visitor_id)

        print("Exists:", Visitor.objects.filter(visitor_id=visitor.visitor_id).exists())

        appointment = None

        if visitor.registration_type == "appointment":
            appointment = Appointment.objects.create(
                visitor_id=visitor,
                appointment_date=appointment_date,
                purpose=visitor.purpose,
            )

            EmailService.send_pending_email(visitor)

        # In-app notification to the host so they see it appear in the
        # bell/notification feed immediately, independent of email delivery.
        VisitorService._notify(
            user=visitor.host,
            organization=organization,
            template_name="Visitor Created",
            context={
                "visitor_name": visitor.name,
                "host_name": visitor.host.first_name if visitor.host else "",
                "appointment_date": str(appointment_date) if appointment_date else "",
            },
            category="visitor_registration",
            status="requested",
            visitor=visitor,
            appointment=appointment,
        )

        return visitor, appointment

    @transaction.atomic
    @staticmethod
    def approve_or_reject(appointment, status):
        if appointment.status != "pending":
            raise ValidationError({"message": "Appointment already processed."})

        appointment.status = status
        appointment.save(update_fields=["status"])

        visitor = appointment.visitor_id
        visitor.approval_status = status
        visitor.save(update_fields=["approval_status"])

        if status == "approved":
            _, qr_image = QRService.generate_qr(visitor)
            try:
                EmailService.send_approved_email(visitor, qr_image)
            except Exception:
                logger.exception(
                    "Failed to send approval email to visitor=%s", visitor.visitor_id
                )
            template_name = "Visitor Approved"
        else:
            try:
                EmailService.send_rejected_email(visitor)
            except Exception:
                logger.exception(
                    "Failed to send rejection email to visitor=%s", visitor.visitor_id
                )
            template_name = "Visitor Rejected"

        # Notify the host that the decision was recorded. This updates the
        # same notification created when the visitor was requested, rather
        # than adding a new one.
        VisitorService._notify(
            user=visitor.host,
            organization=visitor.org_id,
            template_name=template_name,
            context={"visitor_name": visitor.name},
            category="visitor_approval",
            status=status,
            visitor=visitor,
            appointment=appointment,
        )

        return appointment

    @staticmethod
    def allow_visitor_inside(visitor, approval_code):
        try:
            visitor = Visitor.objects.get(approval_code=approval_code)
        except Visitor.DoesNotExist:
            raise ValidationError({"message": "Invalid QR Code"})

        if visitor.approval_status != "approved":
            raise ValidationError({"message": "Visitor is not approved"})

        if visitor.check_in:
            raise ValidationError({"message": "Visitor already checked in"})

        visitor.check_in = timezone.now()
        visitor.security_permission = "allowed"
        visitor.save(update_fields=["check_in", "security_permission"])

        VisitorService._notify(
            user=visitor.host,
            organization=visitor.org_id,
            template_name="Visitor Checked In",
            context={"visitor_name": visitor.name},
            category="visitor_checkin",
            status="checked_in",
            visitor=visitor,
        )

        return visitor

    @staticmethod
    def checkout_visitor(visitor):
        if not visitor.check_in:
            raise ValidationError({"message": "Visitor has not checked in."})

        if visitor.check_out:
            raise ValidationError({"message": "Visitor has already checked out."})

        visitor.check_out = timezone.now()
        visitor.save(update_fields=["check_out"])

        VisitorService._notify(
            user=visitor.host,
            organization=visitor.org_id,
            template_name="Visitor Checked Out",
            context={"visitor_name": visitor.name},
            category="visitor_checkout",
            status="checked_out",
            visitor=visitor,
        )

        return visitor

    @staticmethod
    def _notify(
        user,
        organization,
        template_name,
        context,
        category,
        status,
        visitor=None,
        appointment=None,
    ):
        """
        Wraps NotificationService.notify_visitor_status so a notification
        failure (e.g. a misconfigured template, or a transient logging
        error) never breaks the visitor workflow itself. Visitor creation /
        approval / check-in / check-out must always succeed even if the
        notification side-effect fails.

        `status` is the visitor's current lifecycle stage (requested /
        approved / rejected / checked_in / checked_out). One notification
        row per (visitor, host) is kept and updated in place across all of
        these stages instead of creating a new bell-icon entry each time.

        visitor / appointment are forwarded so the resulting Notification row
        carries visitor_id / appointment_id — this is what lets the frontend
        bell dropdown deep-link into the correct visitor/appointment page.
        """
        try:
            NotificationService.notify_visitor_status(
                user=user,
                organization=organization,
                visitor=visitor,
                status=status,
                template_name=template_name,
                context=context,
                appointment=appointment,
            )
        except Exception:
            logger.exception(
                "Failed to send '%s' notification to user=%s",
                template_name,
                getattr(user, "user_id", None),
            )

    # //QR scanner
    @staticmethod
    def process_qr_scan(approval_code):

        try:
            visitor = Visitor.objects.get(approval_code=approval_code)

        except Visitor.DoesNotExist:
            raise ValidationError({"message": "Invalid QR Code"})

        if visitor.approval_status != "approved":
            raise ValidationError({"message": "Visitor not approved"})

        appointment = Appointment.objects.filter(visitor_id=visitor).first()

        # CHECK IN
        if not visitor.check_in:

            visitor.check_in = timezone.now()
            visitor.security_permission = "allowed"

            visitor.save(update_fields=["check_in", "security_permission"])

            return {"action": "checkin", "visitor": visitor, "appointment": appointment}

        # CHECK OUT
        if visitor.check_in and not visitor.check_out:

            visitor.check_out = timezone.now()

            visitor.save(update_fields=["check_out"])

            if appointment:
                appointment.status = "closed"
                appointment.save()

            return {
                "action": "checkout",
                "visitor": visitor,
                "appointment": appointment,
            }

        raise ValidationError({"message": "Visitor already checked out"})
