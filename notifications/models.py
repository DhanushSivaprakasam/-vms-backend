from django.db import models


class Notification(models.Model):

    TYPE_CHOICES = [
        ("visitor_requested", "Visitor Requested"),
        ("visitor_approved", "Visitor Approved"),
        ("visitor_rejected", "Visitor Rejected"),
    ]

    notification_id = models.AutoField(primary_key=True)

    organization = models.ForeignKey(
        'organization.Organization',
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    visitor = models.ForeignKey(
        'visitors.Visitor',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )

    appointment = models.ForeignKey(
        'visitors.Appointment',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )

    request = models.ForeignKey(
    "visits.VisitRequest",
    on_delete=models.CASCADE,
    null=True,
    blank=True,
    related_name="notifications",
)
    
    type = models.CharField(
        max_length=30,
        choices=TYPE_CHOICES,
        default="visitor_requested",
    )

    STATUS_REQUESTED = "requested"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_CHECKED_IN = "checked_in"
    STATUS_CHECKED_OUT = "checked_out"

    STATUS_CHOICES = [
        (STATUS_REQUESTED, "Requested"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
        (STATUS_CHECKED_IN, "Checked In"),
        (STATUS_CHECKED_OUT, "Checked Out"),
    ]

    # Tracks the visitor's current lifecycle stage for this notification.
    # A single notification row is reused (status updated in place) across
    # requested -> approved/rejected -> checked_in -> checked_out instead of
    # creating a new row for every event, so the bell icon shows one entry
    # per visitor whose status just changes.
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_REQUESTED,
    )

    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "notifications"
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"

    def __str__(self):
        return f"{self.organization.org_name} - {self.title} ({self.user.email})"
class NotificationTemplate(models.Model):
    template_id = models.AutoField(primary_key=True)
    organization = models.ForeignKey(
        'organization.Organization', on_delete=models.CASCADE, related_name='notification_templates'
    )
    template_name = models.CharField(max_length=100)
    subject = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notification_templates"
        verbose_name = "Notification Template"
        verbose_name_plural = "Notification Templates"
        unique_together = ("organization", "template_name")

    def __str__(self):
        return f"{self.organization.org_name} - {self.template_name}"


class NotificationLog(models.Model):
    STATUS_SENT = "SENT"
    STATUS_FAILED = "FAILED"
    STATUS_PENDING = "PENDING"

    STATUS_CHOICES = [
        (STATUS_SENT, "Sent"),
        (STATUS_FAILED, "Failed"),
        (STATUS_PENDING, "Pending"),
    ]

    log_id = models.AutoField(primary_key=True)
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE, related_name="logs")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notification_logs"
        verbose_name = "Notification Log"
        verbose_name_plural = "Notification Logs"

    def __str__(self):
        return f"{self.notification.organization.org_name} - {self.notification.title} ({self.status})"


class NotificationPreference(models.Model):
    preference_id = models.AutoField(primary_key=True)
    organization = models.ForeignKey(
        'organization.Organization', on_delete=models.CASCADE, related_name='notification_preferences'
    )
    user = models.OneToOneField(
        'accounts.User', on_delete=models.CASCADE, related_name='notification_preference'
    )
    email_alerts = models.BooleanField(default=True)
    sms_alerts = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=False)
    visitor_approval_notifications = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "notification_preferences"
        verbose_name = "Notification Preference"
        verbose_name_plural = "Notification Preferences"

    def __str__(self):
        return f"{self.organization.org_name} - {self.user.email}"
