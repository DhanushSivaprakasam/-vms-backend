import logging

from django.template import Template, Context
from django.core.exceptions import ObjectDoesNotExist

from .models import Notification, NotificationLog, NotificationPreference, NotificationTemplate

logger = logging.getLogger(__name__)


class NotificationService:

    @staticmethod
    def send(user, organization, title=None, message=None,
              template_name=None, context=None, category="general"):

        if user is None:
            logger.info(
                "NotificationService.send skipped: no target user (template=%s, category=%s)",
                template_name, category,
            )
            return None

        if organization is None:
            raise ValueError("NotificationService.send requires an organization.")

        context = context or {}

        if template_name:
            subject, body = NotificationService._render_template(organization, template_name, context)
        elif title and message:
            subject, body = title, message
        else:
            raise ValueError("NotificationService.send requires either (title and message) or template_name.")

        notification = Notification.objects.create(
            organization=organization, user=user, title=subject, message=body,
        )

        preference, _ = NotificationPreference.objects.get_or_create(
            organization=organization, user=user,
        )

        # Visitor-approval notifications can be muted independently of the
        # per-channel preferences below.
        if category == "visitor_approval" and not preference.visitor_approval_notifications:
            NotificationService._log(notification, NotificationLog.STATUS_PENDING)
            return notification

        sent_any = False

        if preference.email_alerts:
            NotificationService._send_email(user, subject, body)
            sent_any = True

        if preference.sms_alerts:
            NotificationService._send_sms(user, body)
            sent_any = True

        if preference.push_notifications:
            NotificationService._send_push(user, subject, body)
            sent_any = True

        NotificationService._log(
            notification,
            NotificationLog.STATUS_SENT if sent_any else NotificationLog.STATUS_PENDING,
        )

        return notification

    @staticmethod
    def _render_template(organization, template_name, context):
        try:
            template = NotificationTemplate.objects.get(
                organization=organization, template_name=template_name,
            )
        except ObjectDoesNotExist:
            # Fail soft: log and fall back to a generic message instead of
            # blowing up the calling flow (visitor creation/approval/etc.
            # must succeed even if an admin forgot to configure a template).
            logger.warning(
                "NotificationTemplate '%s' not found for organization %s; falling back to a generic notification.",
                template_name, organization,
            )
            fallback = context.get("fallback_message", template_name)
            return template_name, fallback

        subject = Template(template.subject).render(Context(context))
        body = Template(template.content).render(Context(context))
        return subject, body

    @staticmethod
    def _send_email(user, subject, message):
        # TODO: replace with django.core.mail.send_mail
        logger.info("[EMAIL] to=%s subject=%s", user.email, subject)

    @staticmethod
    def _send_sms(user, message):
        # TODO: replace with Twilio (or similar) integration
        logger.info("[SMS] to=%s", user.mobile_number)

    @staticmethod
    def _send_push(user, subject, message):
        # TODO: replace with Firebase Cloud Messaging (or similar)
        logger.info("[PUSH] user=%s subject=%s", user.user_id, subject)

    @staticmethod
    def _log(notification, status_value):
        NotificationLog.objects.create(notification=notification, status=status_value)
