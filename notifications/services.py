import logging

from django.template import Template, Context
from django.core.exceptions import ObjectDoesNotExist

from .models import (
    Notification,
    NotificationLog,
    NotificationPreference,
    NotificationTemplate,
)

logger = logging.getLogger(__name__)


class NotificationService:

    @staticmethod
    def send(
    user,
    organization,
    title=None,
    message=None,
    template_name=None,
    context=None,
    category=None,
    type="visitor_requested",
    visitor=None,
    appointment=None,
    request=None,
):
        """
        Creates notification from template and saves it.
        """

        preference, _ = NotificationPreference.objects.get_or_create(
            user=user,
            defaults={
                "organization": organization,
            },
        )

        if template_name:
            subject, body = NotificationService._render_template(
                organization,
                template_name,
                context or {},
            )
        else:
            subject = title
            body = message


        notification = Notification.objects.create(
    organization=organization,
    user=user,
    title=subject,
    message=body,
    type=type,
    visitor=visitor,
    appointment=appointment,
     request=request,
        )
        
        if preference.email_alerts:
            NotificationService._send_email(
                user,
                subject,
                body,
            )

        if preference.sms_alerts:
            NotificationService._send_sms(
                user,
                body,
            )

        if preference.push_notifications:
            NotificationService._send_push(
                user,
                subject,
                body,
            )

        NotificationService._log(
            notification,
            "SENT",
        )

        return notification

    @staticmethod
    def notify_visitor_status(
        user,
        organization,
        visitor,
        status,
        template_name=None,
        title=None,
        message=None,
        context=None,
        type=None,
        appointment=None,
        request=None,
    ):
        """
        One notification per (visitor, user) for the whole visitor
        lifecycle. Instead of creating a fresh row for every event
        (requested -> approved/rejected -> checked_in -> checked_out),
        this finds the existing bell-icon notification for that visitor
        and updates its title/message/status in place. If none exists
        yet (first event = visitor created), it creates one.
        """
        preference, _ = NotificationPreference.objects.get_or_create(
            user=user,
            defaults={"organization": organization},
        )

        if template_name:
            subject, body = NotificationService._render_template(
                organization,
                template_name,
                context or {},
            )
        else:
            subject = title
            body = message

        notification = (
            Notification.objects.filter(visitor=visitor, user=user)
            .order_by("-created_at")
            .first()
        )

        if notification:
            notification.title = subject
            notification.message = body
            notification.status = status
            if type:
                notification.type = type
            if appointment is not None:
                notification.appointment = appointment
            if request is not None:
                notification.request = request
            # Surface the update again in the bell dropdown.
            notification.is_read = False
            notification.save(
                update_fields=[
                    "title",
                    "message",
                    "status",
                    "type",
                    "appointment",
                    "request",
                    "is_read",
                    "updated_at",
                ]
            )
        else:
            notification = Notification.objects.create(
                organization=organization,
                user=user,
                title=subject,
                message=body,
                type=type or "visitor_requested",
                status=status,
                visitor=visitor,
                appointment=appointment,
                request=request,
            )

        if preference.email_alerts:
            NotificationService._send_email(user, subject, body)

        if preference.sms_alerts:
            NotificationService._send_sms(user, body)

        if preference.push_notifications:
            NotificationService._send_push(user, subject, body)

        NotificationService._log(notification, "SENT")

        return notification

    @staticmethod
    def _render_template(organization, template_name, context):
        try:
            template = NotificationTemplate.objects.get(
                organization=organization,
                template_name=template_name,
            )

        except ObjectDoesNotExist:
            logger.warning(
                "NotificationTemplate '%s' not found for organization %s",
                template_name,
                organization,
            )

            fallback = (context or {}).get(
    "fallback_message",
    template_name,
)

            return template_name, fallback

        subject = Template(template.subject).render(
            Context(context)
        )

        body = Template(template.content).render(
            Context(context)
        )

        return subject, body

    @staticmethod
    def _send_email(user, subject, message):
        # TODO: Replace with Django send_mail()
        logger.info(
            "[EMAIL] to=%s subject=%s",
            user.email,
            subject,
        )

    @staticmethod
    def _send_sms(user, message):
        # TODO: Replace with Twilio
        logger.info(
            "[SMS] to=%s",
            getattr(user, "mobile_number", ""),
        )

    @staticmethod
    def _send_push(user, subject, message):
        # TODO: Replace with Firebase Cloud Messaging
        logger.info(
            "[PUSH] user=%s subject=%s",
            user.user_id,
            subject,
        )

    @staticmethod
    def _log(notification, status_value):
        NotificationLog.objects.create(
            notification=notification,
            status=status_value,
        )